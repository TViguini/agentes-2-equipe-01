"""Proposta para depois do Marco 3: quando o workflow deve passar o caso ao agente.

A rodada do Marco 3 mostrou o workflow "acertando sem apurar" nos dois casos
fora das rotas. Nos dois, a rota deixou um sinal de que nao alcancou o fato:
- uma consulta devolveu ERRO (T-209: a anuidade nao existe na adquirente);
- a rota de fraude analisou uma transacao, mas o termo extraido do chamado
  aponta para OUTRA transacao do extrato (T-208: technova, e nao a padaria).

ATENCAO: a regra foi escrita DEPOIS de ver as falhas, sobre os mesmos 9 casos.
Ela e uma hipotese a validar com casos novos, nao um resultado.
"""

import re

from .dominio import EXTRATOS


def motivos_para_escalar(chamado: dict, rastro: list) -> list:
    motivos = []
    for p in rastro:
        if str(p.get("saida", "")).startswith("ERRO"):
            motivos.append(f"{p['etapa']} devolveu erro")
    termo = next((p["saida"] for p in rastro if p.get("etapa") == "extrair"), "").strip().lower()
    analisada = next((p.get("argumentos") for p in rastro if p.get("etapa") == "analise_risco_antifraude"), None)
    if termo and analisada:
        citadas = [t["id"] for t in EXTRATOS.get(chamado["usuario"], [])
                   if termo in t["estabelecimento"].lower()]
        if citadas and analisada not in citadas:
            motivos.append(f"a rota analisou {analisada}, mas o chamado fala de {', '.join(citadas)}")
    return motivos
