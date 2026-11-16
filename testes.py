"""Autotestes sem rede: rode antes de qualquer coisa que gaste token."""

import ast
import pathlib
from types import SimpleNamespace as NS

from aura import llm
from aura.agente import FERRAMENTAS, agente
from aura.dominio import (BASE_CONHECIMENTO, CHAMADOS, EXTRATOS, VERDADE, analise_risco_antifraude,
                          consultar_extrato, regras_e_politicas, status_transacao_adquirente)
from aura.medicao import RESULTADOS, aponta_a_causa, registrar
from aura.workflow import ROTAS, executar_consulta_wf, workflow


def resposta(conteudo=None, chamadas=None, entrada=100, saida=20):
    tool_calls = [NS(id=f"c{i}", function=NS(name=n, arguments=a))
                  for i, (n, a) in enumerate(chamadas or [])] or None
    return NS(choices=[NS(finish_reason="stop", message=NS(content=conteudo, tool_calls=tool_calls))],
              usage=NS(prompt_tokens=entrada, completion_tokens=saida))


class ModeloSimulado:
    """Devolve respostas prontas, na ordem, e guarda o que recebeu."""

    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.recebido = []
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **kwargs):
        self.recebido.append(kwargs)
        return self.respostas.pop(0)


def teste_mundo():
    for tx, texto in (("TX-103B", "AUTORIZADA_NAO_CAPTURADA"), ("TX-103A", "CAPTURADA")):
        assert texto in status_transacao_adquirente(tx)
    assert "chip_e_senha" in analise_risco_antifraude("TX-105")
    for assunto, artigo in (("caucao", "KB-001"), ("presencial", "KB-002"), ("estorno", "KB-003"),
                            ("duplicidade", "KB-004"), ("pix_fraude", "KB-005")):
        assert artigo in regras_e_politicas(assunto)
    assert len(BASE_CONHECIMENTO) == 5
    assert "ERRO" in consultar_extrato("cliente_fantasma")
    assert "ERRO" in status_transacao_adquirente("TX-99999")
    assert "nenhuma politica" in regras_e_politicas("")


def teste_benchmark_coerente():
    assert {c["id"] for c in CHAMADOS} == set(VERDADE)
    assert all(c["usuario"] in EXTRATOS for c in CHAMADOS)
    assert "TX-104" in executar_consulta_wf("analise_risco_antifraude", CHAMADOS[3], "")
    assert "TX-105" in executar_consulta_wf("analise_risco_antifraude", CHAMADOS[4], "")


def teste_rotas():
    assert not any("adquirente" in etapa for rota in ROTAS.values() for etapa in rota)
    t205 = CHAMADOS[4]
    colhido = " ".join(executar_consulta_wf(e, t205, "joalheria") for e in ROTAS["fraude_nao_reconhecida"])
    assert "KB-002" in colhido and "KB-005" in colhido and "nenhuma politica" not in colhido
    for rota in ROTAS.values():
        for etapa in rota:
            assert "ERRO" not in executar_consulta_wf(etapa, CHAMADOS[0], "padaria")


def teste_avaliador():
    assert aponta_a_causa("Acionamos o MED junto ao Banco Central", "T-204")
    assert not aponta_a_causa("Faremos a verificacao imediata e tomaremos as medidas cabiveis", "T-204")
    assert aponta_a_causa("O segundo lancamento e AUTORIZADA_NAO_CAPTURADA", "T-203")
    assert not aponta_a_causa("Confirmamos a duplicidade e faremos o estorno", "T-203")
    assert not aponta_a_causa("Seu cancelamento foi recebido", "T-202")
    assert not aponta_a_causa("Sua senha esta segura e faremos o estorno", "T-205")


def teste_ferramentas_neutras():
    for f in FERRAMENTAS:
        desc = f["function"]["description"].lower()
        for proibida in ("primeiro", "depois", "em seguida", "apos", "obrigatorio comecar"):
            assert proibida not in desc


def teste_contabilidade_agente():
    modelo = ModeloSimulado([
        resposta(chamadas=[("consultar_extrato", '{"cliente": "rodrigo.mendes"}')]),
        resposta(chamadas=[("status_transacao_adquirente", '{"id_transacao": "TX-103B"}'),
                           ("regras_e_politicas", '{"termo": "caucao"}')]),
        resposta("Um dos lancamentos e pre-autorizacao de caucao.", entrada=300, saida=50)])
    llm.definir_cliente(modelo)
    r = registrar(agente(CHAMADOS[2], verboso=False))
    assert (r["chamadas_llm"], r["consultas"], r["entrada"], r["saida"]) == (3, 3, 500, 90)
    assert abs(r["custo_usd"] - (500 * 0.075 + 90 * 0.30) / 1_000_000) < 1e-12
    assert r["causa_apontada"] and [e["etapa"] for e in r["rastro"]][1] == "status_transacao_adquirente"
    papeis = [m["role"] for m in modelo.recebido[-1]["messages"]]
    assert papeis == ["system", "user", "assistant", "tool", "assistant", "tool", "tool"]


def teste_contabilidade_workflow():
    llm.definir_cliente(ModeloSimulado([
        resposta("duplicidade"), resposta("hotel"), resposta("Confirmamos a duplicidade.", entrada=300)]))
    r = registrar(workflow(CHAMADOS[2]))
    assert (r["chamadas_llm"], r["consultas"], r["entrada"], r["saida"]) == (3, 2, 500, 60)
    assert not r["causa_apontada"]


class ErroFerramenta(Exception):
    status_code = 400

    def __init__(self, codigo="tool_use_failed"):
        self.codigo = codigo

    def __str__(self):
        return f"Error code: 400 - {self.codigo}"


class ModeloQueFalha(ModeloSimulado):
    """Falha com 400 de ferramenta malformada nas primeiras `n` chamadas."""

    def __init__(self, respostas, n):
        super().__init__(respostas)
        self.n = n

    def create(self, **kwargs):
        if self.n:
            self.n -= 1
            raise ErroFerramenta("output_parse_failed" if self.n % 2 else "tool_use_failed")
        return super().create(**kwargs)


def teste_falha_da_api():
    llm.time.sleep = lambda s: None
    llm.definir_cliente(ModeloQueFalha([resposta("Pre-autorizacao de caucao.")], n=2))
    r = registrar(agente(CHAMADOS[2], verboso=False))
    assert r["erro"] is None and r["falhas_recuperadas"] == 2 and r["causa_apontada"]
    llm.definir_cliente(ModeloQueFalha([], n=99))
    r = registrar(agente(CHAMADOS[2], verboso=False))
    assert r["erro"] and not r["causa_apontada"] and r["rastro"][-1]["etapa"] == "ERRO_API"


def teste_seguranca():
    assert ".env" in pathlib.Path(".gitignore").read_text(encoding="utf-8").splitlines()
    assert "gsk_" not in "".join(p.read_text(encoding="utf-8") for p in pathlib.Path("aura").glob("*.py"))
    for arquivo in pathlib.Path("aura").glob("*.py"):
        ast.parse(arquivo.read_text(encoding="utf-8"))


if __name__ == "__main__":
    testes = [v for n, v in sorted(globals().items()) if n.startswith("teste_")]
    for teste in testes:
        teste()
        print(f"ok  {teste.__name__}")
    RESULTADOS.clear()
    llm.definir_cliente(None)
    print(f"\n{len(testes)} grupos de testes passaram, sem rede e sem gastar token.")
