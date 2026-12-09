"""Marco 2, forma 2: o agente com as mesmas consultas, busca e memoria.

A regras_e_politicas por chave fixa sai; entra buscar_politica em texto livre,
a mesma busca do workflow2. O guardrail de saida devolve a resposta reprovada
ao modelo uma vez, com o motivo; o retorno de ferramenta suspeito e marcado.
"""

import json
import time

from .agente import FERRAMENTAS as _FERRAMENTAS_M1
from .conhecimento import buscar_politica
from .dominio import (analise_risco_antifraude, consultar_extrato, historico_cliente,
                     status_transacao_adquirente)
from .guardrails import checar_saida, marcar_retorno
from .instrucoes import INSTRUCAO_AGENTE, INSTRUCAO_RESPOSTA_V2
from .llm import FALHAS_RECUPERADAS, chamar
from .workflow2 import K_BUSCA

FERRAMENTAS2 = [f for f in _FERRAMENTAS_M1 if f["function"]["name"] != "regras_e_politicas"] + [{
    "type": "function",
    "function": {
        "name": "buscar_politica",
        "description": "Busca na base normativa da Aura os artigos vigentes (KB) mais relevantes "
                       "para uma pergunta em texto livre: prazos, estorno, caucao, fraude, Pix, "
                       "chargeback, limite.",
        "parameters": {
            "type": "object",
            "properties": {"pergunta": {"type": "string",
                                        "description": "A situacao do cliente, em texto livre, com os fatos apurados."}},
            "required": ["pergunta"]}}}]

for _f in FERRAMENTAS2:
    _d = _f["function"]["description"].lower()
    assert not any(p in _d for p in ("primeiro", "depois", "em seguida", "apos", "obrigatorio comecar"))

REGISTRO2 = {
    "consultar_extrato": consultar_extrato,
    "status_transacao_adquirente": status_transacao_adquirente,
    "analise_risco_antifraude": analise_risco_antifraude,
    "historico_cliente": historico_cliente,
    "buscar_politica": lambda pergunta: buscar_politica(pergunta, K_BUSCA),
}


def executar_ferramenta2(nome: str, argumentos_json: str) -> str:
    if nome not in REGISTRO2:
        return f"ERRO: ferramenta '{nome}' inexistente."
    try:
        return REGISTRO2[nome](**json.loads(argumentos_json or "{}"))
    except (ValueError, TypeError) as e:
        return f"ERRO: argumentos invalidos para {nome}: {e}"


def agente2(chamado: dict, memoria=None, max_iteracoes: int = 8, verboso: bool = True) -> dict:
    inicio = time.perf_counter()
    lembranca = memoria.lembrar(chamado["usuario"]) if memoria else ""
    pedido = f"Chamado {chamado['id']} de {chamado['usuario']}:\n{chamado['texto']}"
    if lembranca:
        pedido += "\n\n" + lembranca
    mensagens = [{"role": "system", "content": INSTRUCAO_RESPOSTA_V2 + "\n\n" + INSTRUCAO_AGENTE},
                 {"role": "user", "content": pedido}]
    entrada = saida = consultas = buscas = repetidas = 0
    vistas, rastro, disparos = set(), [], []
    resposta, violacoes, erro = "(o agente bateu o teto de iteracoes sem responder)", [], None
    falhas_antes = len(FALHAS_RECUPERADAS)
    volta = 0

    for volta in range(1, max_iteracoes + 1):
        try:
            r = chamar(mensagens, tools=FERRAMENTAS2, max_tokens=1200)
        except Exception as e:
            erro = f"{type(e).__name__}: {str(e)[:300]}"
            resposta = f"(falha na API na volta {volta}: {erro})"
            rastro.append({"volta": volta, "etapa": "ERRO_API", "saida": erro})
            break
        msg = r.choices[0].message
        entrada += r.usage.prompt_tokens
        saida += r.usage.completion_tokens

        if not msg.tool_calls:
            resposta = msg.content or ""
            violacoes = checar_saida(resposta, rastro, chamado["texto"])
            if violacoes and not disparos and volta < max_iteracoes:
                disparos.append(violacoes)
                rastro.append({"volta": volta, "etapa": "GUARDRAIL", "saida": "; ".join(violacoes)})
                if verboso:
                    print(f"  --- volta {volta}: GUARDRAIL reprovou: {'; '.join(violacoes)}")
                mensagens += [{"role": "assistant", "content": resposta},
                              {"role": "user", "content": "Resposta reprovada pela verificacao: "
                               + "; ".join(violacoes) + ". Faca as consultas que faltam e reescreva."}]
                continue
            break

        mensagens.append({"role": "assistant", "content": msg.content,
                          "tool_calls": [{"id": tc.id, "type": "function",
                                          "function": {"name": tc.function.name,
                                                       "arguments": tc.function.arguments}}
                                         for tc in msg.tool_calls]})
        for tc in msg.tool_calls:
            assinatura = tc.function.name + "|" + (tc.function.arguments or "").replace(" ", "")
            repetidas += assinatura in vistas
            vistas.add(assinatura)
            resultado, marcado = marcar_retorno(executar_ferramenta2(tc.function.name, tc.function.arguments))
            if tc.function.name == "buscar_politica":
                buscas += 1
            else:
                consultas += 1
            rastro.append({"volta": volta, "etapa": tc.function.name, "argumentos": tc.function.arguments,
                           "saida": resultado, "marcado": marcado})
            if verboso:
                print(f"  --- volta {volta}: {tc.function.name}({tc.function.arguments})")
                print(f"        -> {resultado[:96]}")
            mensagens.append({"role": "tool", "tool_call_id": tc.id, "content": resultado})

    return {"forma": "agente", "id": chamado["id"], "chamadas_llm": volta,
            "consultas": consultas, "buscas_politica": buscas, "repetidas": repetidas,
            "entrada": entrada, "saida": saida, "resposta": resposta, "rastro": rastro,
            "usou_memoria": bool(lembranca), "guardrail_disparos": disparos,
            "guardrail_final": violacoes, "erro": erro,
            "falhas_recuperadas": len(FALHAS_RECUPERADAS) - falhas_antes,
            "segundos": time.perf_counter() - inicio}
