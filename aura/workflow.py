"""Forma 1: o Python decide a rota."""

import time

from .dominio import EXTRATOS, analise_risco_antifraude, consultar_extrato, regras_e_politicas
from .instrucoes import INSTRUCAO_RESPOSTA
from .llm import chamar

# ---------------------------------------------------------------------
# A FORMA 1: WORKFLOW (PADRAO DE ROTEAMENTO)
# ---------------------------------------------------------------------

CATEGORIAS = ["duplicidade", "estorno_cancelamento", "fraude_nao_reconhecida"]

# A rota nomeia cada consulta, inclusive qual politica buscar.
# A rota de fraude busca as duas politicas de fraude, para o workflow nao
# partir em desvantagem: a comparacao tem de ser justa com a forma barata.
ROTAS = {
    "duplicidade":            ["consultar_extrato", "politica_duplicidade"],
    "estorno_cancelamento":   ["consultar_extrato", "politica_estorno"],
    "fraude_nao_reconhecida": ["analise_risco_antifraude", "politica_presencial",
                               "politica_pix_fraude"],
}


def wf_classificar(texto: str):
    """Chamada 1: em qual categoria de contestacao o chamado cai."""
    r = chamar([
        {"role": "system", "content":
         "Classifique a mensagem do cliente em UMA palavra, exatamente uma de: "
         "duplicidade, estorno_cancelamento, fraude_nao_reconhecida. Responda so a palavra."},
        {"role": "user", "content": texto}], max_tokens=400)
    bruto = (r.choices[0].message.content or "").strip().lower()
    escolha = next((c for c in CATEGORIAS if c in bruto), "duplicidade")
    return escolha, r.usage.prompt_tokens, r.usage.completion_tokens


def wf_extrair(texto: str):
    """Chamada 2: extrair palavra-chave do estabelecimento ou termo de busca."""
    r = chamar([
        {"role": "system", "content":
         "Extraia o nome do estabelecimento ou palavra principal da contestacao "
         "(ex: padaria, hotel, cinestream, joalheria, pix). Responda SO o termo."},
        {"role": "user", "content": texto}], max_tokens=400)
    termo = (r.choices[0].message.content or "").strip().lower()
    return termo, r.usage.prompt_tokens, r.usage.completion_tokens


def executar_consulta_wf(nome_func: str, chamado: dict, termo: str) -> str:
    """Traduz uma etapa da rota. Sem ID no texto, a rota de fraude olha o
    lancamento mais recente do cliente."""
    usuario = chamado["usuario"]
    if nome_func == "consultar_extrato":
        return consultar_extrato(usuario, termo)
    if nome_func == "analise_risco_antifraude":
        txs = EXTRATOS.get(usuario, [])
        recente = max(txs, key=lambda t: t["data"])["id"] if txs else ""
        return analise_risco_antifraude(recente)
    if nome_func.startswith("politica_"):
        return regras_e_politicas(nome_func.removeprefix("politica_"))
    return f"ERRO: etapa desconhecida {nome_func}"


def workflow(chamado: dict) -> dict:
    """Execucao estrita do workflow: 3 chamadas ao modelo e rota fixa."""
    inicio = time.perf_counter()
    texto = chamado["texto"]
    cat, p1, c1 = wf_classificar(texto)
    termo, p2, c2 = wf_extrair(texto)

    funcoes = ROTAS[cat]
    rastro = [{"etapa": "classificar", "saida": cat}, {"etapa": "extrair", "saida": termo}]
    evidencias = []
    for fn in funcoes:
        res = executar_consulta_wf(fn, chamado, termo)
        evidencias.append(f"{fn}: {res}")
        rastro.append({"etapa": fn, "saida": res})

    r_fim = chamar([
        {"role": "system", "content": INSTRUCAO_RESPOSTA},
        {"role": "user", "content":
         f"Chamado {chamado['id']} de {chamado['usuario']}:\n{texto}\n\n"
         f"Categoria: {cat}\n\nEvidencias coletadas:\n" + "\n".join(evidencias)}],
        max_tokens=800)
    return {"forma": "workflow", "id": chamado["id"], "categoria": cat,
            "chamadas_llm": 3, "consultas": len(funcoes),
            "entrada": p1 + p2 + r_fim.usage.prompt_tokens,
            "saida": c1 + c2 + r_fim.usage.completion_tokens,
            "resposta": r_fim.choices[0].message.content or "",
            "rastro": rastro, "segundos": time.perf_counter() - inicio}
