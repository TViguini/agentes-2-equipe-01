"""Forma 2: o modelo decide a proxima consulta."""

import json
import time

from .dominio import (analise_risco_antifraude, consultar_extrato, historico_cliente,
                     regras_e_politicas, status_transacao_adquirente)
from .instrucoes import INSTRUCAO_AGENTE, INSTRUCAO_RESPOSTA
from .llm import FALHAS_RECUPERADAS, chamar

# ---------------------------------------------------------------------
# AS CINCO FERRAMENTAS DO AGENTE (JSON SCHEMA NATIVO)
# ---------------------------------------------------------------------

FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": "consultar_extrato",
            "description": "Consulta os lancamentos recentes do cliente no extrato, com datas, valores e estabelecimentos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "cliente": {"type": "string", "description": "Nome de usuario do cliente (ex: marcos.silva)"},
                    "termo_busca": {"type": "string", "description": "Palavra-chave opcional para filtrar lancamento"}
                },
                "required": ["cliente"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "status_transacao_adquirente",
            "description": "Verifica na processadora/adquirente se uma transacao foi liquidada (capturada), se e apenas caucao/pre-autorizacao ou se foi estornada.",
            "parameters": {
                "type": "object",
                "properties": {
                    "id_transacao": {"type": "string", "description": "Identificador da transacao (ex: TX-103A, TX-103B)"}
                },
                "required": ["id_transacao"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analise_risco_antifraude",
            "description": "Obtem o metodo de autenticacao de seguranca (chip+senha, biometria, 3DS, app) e score de risco da transacao.",
            "parameters": {
                "type": "object",
                "properties": {
                    "id_transacao": {"type": "string", "description": "Identificador da transacao (ex: TX-105)"}
                },
                "required": ["id_transacao"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "regras_e_politicas",
            "description": "Consulta artigos normativos sobre regras de contestacao, prazos de estorno, caucao e fraudes.",
            "parameters": {
                "type": "object",
                "properties": {
                    "termo": {"type": "string", "description": "Assunto: duplicidade, caucao, estorno, presencial, pix_fraude"}
                },
                "required": ["termo"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "historico_cliente",
            "description": "Consulta o perfil comportamental do cliente, score interno e contestações abertas no passado.",
            "parameters": {
                "type": "object",
                "properties": {
                    "cliente": {"type": "string", "description": "Nome de usuario do cliente (ex: camila.rocha)"}
                },
                "required": ["cliente"]
            }
        }
    }
]

# Assert de controle experimental: nenhuma descricao pode ditar ordem de uso
for f in FERRAMENTAS:
    desc = f["function"]["description"].lower()
    for proibida in ["primeiro", "depois", "em seguida", "apos", "obrigatorio comecar"]:
        assert proibida not in desc, f"Ferramenta {f['function']['name']} induz ordem com '{proibida}'!"



# ---------------------------------------------------------------------
# O LACO DO AGENTE (TOOL CALLING)
# ---------------------------------------------------------------------

REGISTRO_FERRAMENTAS = {
    "consultar_extrato": consultar_extrato,
    "status_transacao_adquirente": status_transacao_adquirente,
    "analise_risco_antifraude": analise_risco_antifraude,
    "regras_e_politicas": regras_e_politicas,
    "historico_cliente": historico_cliente,
}


def executar_ferramenta(nome: str, argumentos_json: str) -> str:
    """Executa a ferramenta sem nunca levantar excecao para o agente."""
    if nome not in REGISTRO_FERRAMENTAS:
        return f"ERRO: ferramenta '{nome}' inexistente."
    try:
        args = json.loads(argumentos_json or "{}")
        return REGISTRO_FERRAMENTAS[nome](**args)
    except (ValueError, TypeError) as e:
        return f"ERRO: argumentos invalidos para {nome}: {e}"


def agente(chamado: dict, max_iteracoes: int = 8, verboso: bool = True) -> dict:
    """O laco no canal nativo. Nenhuma rota: so as ferramentas e a pergunta."""
    inicio = time.perf_counter()
    mensagens = [
        {"role": "system", "content": INSTRUCAO_RESPOSTA + "\n\n" + INSTRUCAO_AGENTE},
        {"role": "user", "content":
         f"Chamado {chamado['id']} de {chamado['usuario']}:\n{chamado['texto']}"}]
    entrada = saida = consultas = repetidas = 0
    vistas = set()
    rastro = []
    resposta = "(o agente bateu o teto de iteracoes sem responder)"

    falhas_antes = len(FALHAS_RECUPERADAS)
    erro = None
    for volta in range(1, max_iteracoes + 1):
        try:
            r = chamar(mensagens, tools=FERRAMENTAS, max_tokens=1200)
        except Exception as e:
            erro = f"{type(e).__name__}: {str(e)[:300]}"
            resposta = f"(falha na API na volta {volta}: {erro})"
            rastro.append({"volta": volta, "etapa": "ERRO_API", "saida": erro})
            if verboso:
                print(f"  --- volta {volta}: ERRO DA API, caso registrado como falha")
            break
        msg = r.choices[0].message
        entrada += r.usage.prompt_tokens
        saida += r.usage.completion_tokens

        if not msg.tool_calls:
            resposta = msg.content or ""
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
            resultado = executar_ferramenta(tc.function.name, tc.function.arguments)
            consultas += 1
            rastro.append({"volta": volta, "etapa": tc.function.name,
                           "argumentos": tc.function.arguments, "saida": resultado})
            if verboso:
                print(f"  --- volta {volta}: {tc.function.name}({tc.function.arguments})")
                print(f"        -> {resultado[:96]}")
            mensagens.append({"role": "tool", "tool_call_id": tc.id, "content": resultado})

    return {"forma": "agente", "id": chamado["id"], "chamadas_llm": volta,
            "consultas": consultas, "repetidas": repetidas,
            "entrada": entrada, "saida": saida, "resposta": resposta,
            "rastro": rastro, "erro": erro,
            "falhas_recuperadas": len(FALHAS_RECUPERADAS) - falhas_antes,
            "segundos": time.perf_counter() - inicio}
