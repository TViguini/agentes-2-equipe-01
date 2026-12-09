"""Marco 2, forma 1: workflow com integracao, busca na base e memoria.

Tres mudancas em relacao ao Marco 1, todas etapas fixas em Python, sem
chamada a mais ao modelo:
- integracao: as rotas de duplicidade e estorno consultam a adquirente de cada
  lancamento encontrado (corrige o T-203 por construcao);
- conhecimento externo: a politica vem da busca na base, com a evidencia
  colhida como consulta, e nao de uma chave fixa por rota;
- memoria: os fatos de atendimentos anteriores do cliente entram no contexto.
E um guardrail de saida: resposta reprovada e redigida de novo, uma vez.
"""

import re
import time

from .conhecimento import buscar_politica
from .dominio import EXTRATOS, analise_risco_antifraude, consultar_extrato, status_transacao_adquirente
from .guardrails import checar_saida
from .instrucoes import INSTRUCAO_RESPOSTA_V2
from .llm import chamar
from .workflow import wf_classificar, wf_extrair

ROTAS2 = {
    "duplicidade":            ["consultar_extrato", "adquirente_dos_lancamentos", "politica"],
    "estorno_cancelamento":   ["consultar_extrato", "adquirente_dos_lancamentos", "politica"],
    "fraude_nao_reconhecida": ["analise_risco_antifraude", "politica"],
}
K_BUSCA = 3
MAX_LANCAMENTOS = 3


def _passo(etapa: str, argumentos: str, saida: str) -> dict:
    return {"etapa": etapa, "argumentos": argumentos, "saida": saida}


def executar_rota(cat: str, chamado: dict, termo: str) -> list:
    """Roda a rota fixa e devolve os passos, na ordem."""
    usuario, passos = chamado["usuario"], []
    for etapa in ROTAS2[cat]:
        if etapa == "consultar_extrato":
            passos.append(_passo(etapa, f"{usuario}|{termo}", consultar_extrato(usuario, termo)))
        elif etapa == "adquirente_dos_lancamentos":
            extrato = next((p["saida"] for p in passos if p["etapa"] == "consultar_extrato"), "")
            for tx in list(dict.fromkeys(re.findall(r"TX-\d+[A-Z]?", extrato)))[:MAX_LANCAMENTOS]:
                passos.append(_passo("status_transacao_adquirente", tx, status_transacao_adquirente(tx)))
        elif etapa == "analise_risco_antifraude":
            txs = EXTRATOS.get(usuario, [])
            recente = max(txs, key=lambda t: t["data"])["id"] if txs else ""
            passos.append(_passo(etapa, recente, analise_risco_antifraude(recente)))
        elif etapa == "politica":
            consulta = " ".join([cat, chamado["texto"]] + [p["saida"] for p in passos])
            passos.append(_passo("politica", f"k={K_BUSCA}", buscar_politica(consulta, K_BUSCA)))
    return passos


def _redigir(chamado: dict, cat: str, passos: list, lembranca: str, extra: list | None = None):
    evidencias = "\n".join(f"- {p['etapa']}({p['argumentos']}): {p['saida']}" for p in passos)
    conteudo = (f"Chamado {chamado['id']} de {chamado['usuario']}:\n{chamado['texto']}\n\n"
                f"Categoria: {cat}\n\nEvidencias coletadas agora:\n{evidencias}")
    if lembranca:
        conteudo += "\n\n" + lembranca
    mensagens = [{"role": "system", "content": INSTRUCAO_RESPOSTA_V2},
                 {"role": "user", "content": conteudo}] + (extra or [])
    return chamar(mensagens, max_tokens=800)


def workflow2(chamado: dict, memoria=None) -> dict:
    inicio = time.perf_counter()
    lembranca = memoria.lembrar(chamado["usuario"]) if memoria else ""
    cat, p1, c1 = wf_classificar(chamado["texto"])
    termo, p2, c2 = wf_extrair(chamado["texto"])
    passos = executar_rota(cat, chamado, termo)
    rastro = [{"etapa": "classificar", "saida": cat}, {"etapa": "extrair", "saida": termo}] + passos

    r = _redigir(chamado, cat, passos, lembranca)
    entrada, saida, chamadas = p1 + p2 + r.usage.prompt_tokens, c1 + c2 + r.usage.completion_tokens, 3
    resposta = r.choices[0].message.content or ""
    violacoes = checar_saida(resposta, rastro, chamado["texto"])
    disparos = []
    if violacoes:
        disparos.append(violacoes)
        rastro.append({"etapa": "GUARDRAIL", "saida": "; ".join(violacoes)})
        r = _redigir(chamado, cat, passos, lembranca, [
            {"role": "assistant", "content": resposta},
            {"role": "user", "content": "Resposta reprovada pela verificacao: " + "; ".join(violacoes)
             + ". Reescreva corrigindo isso, usando so as evidencias acima."}])
        entrada, saida, chamadas = entrada + r.usage.prompt_tokens, saida + r.usage.completion_tokens, 4
        resposta = r.choices[0].message.content or ""
        violacoes = checar_saida(resposta, rastro, chamado["texto"])

    consultas = sum(1 for p in passos if p["etapa"] != "politica")
    return {"forma": "workflow", "id": chamado["id"], "categoria": cat,
            "chamadas_llm": chamadas, "consultas": consultas,
            "buscas_politica": sum(1 for p in passos if p["etapa"] == "politica"),
            "entrada": entrada, "saida": saida, "resposta": resposta, "rastro": rastro,
            "usou_memoria": bool(lembranca), "guardrail_disparos": disparos,
            "guardrail_final": violacoes, "erro": None,
            "segundos": time.perf_counter() - inicio}
