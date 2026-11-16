"""Roda os cinco chamados nas duas formas e salva a medicao e o rastro.

Gasta cota: uns 10 minutos, por causa das pausas de 60 s entre chamados.
Saidas: resultados/tabela.txt e resultados/rastro.jsonl
"""

import argparse
import json
import pathlib
import time

from aura.agente import agente
from aura.dominio import CHAMADOS, VERDADE
from aura.llm import LLM_MODEL
from aura.medicao import RESULTADOS, linhas_tabela, registrar
from aura.workflow import workflow


SAIDA = pathlib.Path("resultados")


def salvar() -> None:
    """Grava depois de cada chamado: uma falha no meio nao apaga o que ja rodou."""
    SAIDA.mkdir(exist_ok=True)
    with (SAIDA / "rastro.jsonl").open("w", encoding="utf-8") as f:
        for r in RESULTADOS:
            f.write(json.dumps({**r, "modelo": LLM_MODEL,
                                "causa_verdadeira": VERDADE[r["id"]]["causa"]},
                               ensure_ascii=False) + "\n")
    (SAIDA / "tabela.txt").write_text("\n".join(linhas_tabela()) + "\n", encoding="utf-8")


def rodar(funcao, nome: str, pausa: int) -> None:
    print(f"\n=== {nome} ===")
    for i, chamado in enumerate(CHAMADOS):
        print(f"\n>>> {chamado['id']} ({chamado['usuario']})")
        try:
            r = registrar(funcao(chamado))
        except Exception as e:  # falha fora do laco do agente: registra e segue
            erro = f"{type(e).__name__}: {str(e)[:300]}"
            r = registrar({"forma": nome, "id": chamado["id"], "chamadas_llm": 0,
                           "consultas": 0, "entrada": 0, "saida": 0,
                           "resposta": f"(falha na API: {erro})", "erro": erro,
                           "rastro": []})
        salvar()
        extra = " | ERRO" if r.get("erro") else ""
        print(f"    LLM {r['chamadas_llm']} | consultas {r['consultas']} | "
              f"US$ {r['custo_usd']:.6f} | causa: {'SIM' if r['causa_apontada'] else 'nao'}{extra}")
        if i < len(CHAMADOS) - 1:
            time.sleep(pausa)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pausa", type=int, default=60, help="segundos entre chamados")
    args = parser.parse_args()

    rodar(workflow, "workflow", args.pausa)
    time.sleep(args.pausa)
    rodar(agente, "agente", args.pausa)

    salvar()
    print("\n" + "\n".join(linhas_tabela()) +
          "\n\nSalvo em resultados/. Leia cada resposta antes de concluir.")


if __name__ == "__main__":
    main()
