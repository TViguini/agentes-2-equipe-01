"""Avaliador, registro e tabela comparativa."""

import re
import unicodedata

from .dominio import VERDADE
from .llm import custo_dolares

# ---------------------------------------------------------------------
# O AVALIADOR. Procura termos da causa, com fronteira de palavra para que
# "med" nao case dentro de "imediato" ou "medidas".
# ---------------------------------------------------------------------


def normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFD", (texto or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def aponta_a_causa(resposta: str, chamado_id: str) -> bool:
    """A resposta menciona algum termo da causa verdadeira?"""
    texto = normalizar(resposta)
    for termo in VERDADE[chamado_id]["termos"]:
        fim = r"(?![a-z0-9])" if len(termo) <= 3 else ""
        if re.search(r"(?<![a-z0-9])" + re.escape(normalizar(termo)) + fim, texto):
            return True
    return False


def declarou_ignorancia(resposta: str) -> bool:
    """A resposta declarou que nao conseguiu apurar a causa?"""
    marcas = ["nao foi possivel", "nao consegui", "sem evidencia", "falta apurar",
              "inconclusivo", "nao identifiquei", "preciso de mais informacoes",
              "poderia informar"]
    texto = normalizar(resposta)
    return any(normalizar(m) in texto for m in marcas)


# ---------------------------------------------------------------------
# REGISTRO E TABELA COMPARATIVA
# ---------------------------------------------------------------------

RESULTADOS = []


def registrar(r: dict) -> dict:
    r["custo_usd"] = custo_dolares(r["entrada"], r["saida"])
    r["causa_apontada"] = aponta_a_causa(r["resposta"], r["id"])
    r["admitiu_ignorancia"] = declarou_ignorancia(r["resposta"])
    RESULTADOS.append(r)
    return r


def linhas_tabela() -> list:
    linhas = [f"{'caso':>6}  {'forma':>9}  {'LLM':>3}  {'cons':>4}  {'tokens':>6}  "
              f"{'US$':>10}  {'causa':>5}", "-" * 58]
    for r in RESULTADOS:
        causa = "SIM" if r["causa_apontada"] else "nao"
        linhas.append(f"{r['id']:>6}  {r['forma']:>9}  {r['chamadas_llm']:>3}  "
                      f"{r['consultas']:>4}  {r['entrada'] + r['saida']:>6}  "
                      f"{r['custo_usd']:>10.6f}  {causa:>5}")
    linhas.append("-" * 58)
    for forma in ("workflow", "agente"):
        sub = [r for r in RESULTADOS if r["forma"] == forma]
        if sub:
            acertos = sum(r["causa_apontada"] for r in sub)
            custo = sum(r["custo_usd"] for r in sub)
            tokens = sum(r["entrada"] + r["saida"] for r in sub)
            linhas.append(f"{forma:>8}: {acertos}/{len(sub)} causas | "
                          f"US$ {custo:.6f} | {tokens} tokens")
    return linhas


def tabela() -> None:
    print("\n".join(linhas_tabela()))
