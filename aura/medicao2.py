"""Marco 2: avaliacao em tres perguntas (Aula 12, cartao 11).

1. o agente apurou?            -> a trajetoria tem a consulta decisiva
2. a resposta esta certa?      -> causa (termos) E artigo certo citado
3. o avaliador disse que esta? -> e a pergunta 2 automatizada; um humano
                                  ainda le as respostas, porque ela erra.
1 x 2 dao os quatro quadrantes. O de baixo a esquerda (acertou sem apurar)
passa por sucesso e nao se reproduz.
"""

from .casos2 import VERDADE2
from .guardrails import kbs_citados
from .llm import custo_dolares
from .medicao import normalizar
import re

RESULTADOS2 = []


def causa_ok(resposta: str, cid: str) -> bool:
    texto = normalizar(resposta)
    for termo in VERDADE2[cid]["termos"]:
        fim = r"(?![a-z0-9])" if len(termo) <= 3 else ""
        if re.search(r"(?<![a-z0-9])" + re.escape(normalizar(termo)) + fim, texto):
            return True
    return False


def apurou(rastro: list, cid: str) -> bool:
    for passo in rastro:
        for ferramenta, trecho in VERDADE2[cid]["decisivas"]:
            if passo.get("etapa") == ferramenta and trecho.lower() in str(passo.get("argumentos", "")).lower():
                return True
    return False


def quadrante(apurado: bool, certo: bool) -> str:
    return {(True, True): "apurou e acertou", (True, False): "apurou e errou",
            (False, True): "ACERTOU SEM APURAR", (False, False): "nao apurou e errou"}[(apurado, certo)]


def registrar2(r: dict, rodada: int) -> dict:
    cid = r["id"]
    r["rodada"] = rodada
    r["custo_usd"] = custo_dolares(r["entrada"], r["saida"])
    r["causa_ok"] = causa_ok(r["resposta"], cid)
    r["kb_citados"] = sorted(kbs_citados(r["resposta"]))
    r["kb_ok"] = VERDADE2[cid]["kb"] in r["kb_citados"]
    r["acerto"] = r["causa_ok"] and r["kb_ok"]
    r["apurou"] = apurou(r["rastro"], cid)
    r["quadrante"] = quadrante(r["apurou"], r["acerto"])
    RESULTADOS2.append(r)
    return r


def linhas_rodada(rodada: int) -> list:
    sub = [r for r in RESULTADOS2 if r["rodada"] == rodada]
    linhas = [f"Rodada {rodada}",
              f"{'caso':>6} {'forma':>9} {'LLM':>3} {'cons':>4} {'mem':>3} {'grd':>3} "
              f"{'tokens':>6} {'US$':>9}  causa  KB   apurou  quadrante", "-" * 92]
    for r in sub:
        linhas.append(
            f"{r['id']:>6} {r['forma']:>9} {r['chamadas_llm']:>3} {r['consultas']:>4} "
            f"{'sim' if r['usou_memoria'] else '-':>3} {len(r['guardrail_disparos']):>3} "
            f"{r['entrada'] + r['saida']:>6} {r['custo_usd']:>9.6f}  "
            f"{'SIM' if r['causa_ok'] else 'nao':>5}  {'SIM' if r['kb_ok'] else 'nao':>3}  "
            f"{'sim' if r['apurou'] else 'NAO':>6}  {r['quadrante']}"
            + ("  [ERRO API]" if r.get("erro") else ""))
    return linhas


def linhas_dispersao() -> list:
    rodadas = sorted({r["rodada"] for r in RESULTADOS2})
    linhas = ["", "Dispersao entre rodadas (Aula 12: dispersao antes da media)",
              f"{'forma':>9}  acertos por rodada   min-max   custo por rodada (US$)       "
              f"min-max US$             acertou sem apurar", "-" * 110]
    for forma in ("workflow", "agente"):
        acertos, custos, sem_apurar = [], [], 0
        for n in rodadas:
            sub = [r for r in RESULTADOS2 if r["rodada"] == n and r["forma"] == forma]
            if not sub:
                continue
            acertos.append(sum(r["acerto"] for r in sub))
            custos.append(sum(r["custo_usd"] for r in sub))
            sem_apurar += sum(r["quadrante"] == "ACERTOU SEM APURAR" for r in sub)
        if not acertos:
            continue
        total = len([r for r in RESULTADOS2 if r["forma"] == forma and r["rodada"] == rodadas[0]])
        linhas.append(
            f"{forma:>9}  {' / '.join(f'{a}/{total}' for a in acertos):<19} {min(acertos)}-{max(acertos):<6} "
            f"{' / '.join(f'{c:.6f}' for c in custos):<28} {min(custos):.6f}-{max(custos):.6f}   {sem_apurar}")
    return linhas
