"""Marcos 2 e 3: roda os chamados nas duas formas, varias rodadas.

Gasta cota. Saidas: rastro.jsonl (tudo), tabela.txt (por rodada e dispersao)
e memoria_<forma>_r<n>.json (o que cada forma lembrou).

    python rodar_marco2.py                              # Marco 3: 9 casos, 3 rodadas (~55 min)
    python rodar_marco2.py --casos marco2               # os 7 casos do Marco 2
    python rodar_marco2.py --sem-memoria --formas agente --casos T-206,T-207
                                                        # ablacao da memoria (~5 min)
    python rodar_marco2.py --rodadas 1                  # uma rodada so, para testar
    python rodar_marco2.py --continuar                  # retoma do ponto onde parou
"""

import argparse
import json
import pathlib
import time

from aura.agente2 import agente2
from aura.casos2 import CHAMADOS2, CHAMADOS3, VERDADE2
from aura.llm import LLM_MODEL
from aura.medicao2 import RESULTADOS2, linhas_dispersao, linhas_rodada, registrar2
from aura.memoria import Memoria
from aura.workflow2 import workflow2

FORMAS = {"workflow": workflow2, "agente": agente2}


def salvar(saida: pathlib.Path) -> None:
    saida.mkdir(exist_ok=True)
    with (saida / "rastro.jsonl").open("w", encoding="utf-8") as f:
        for r in RESULTADOS2:
            f.write(json.dumps({**r, "modelo": LLM_MODEL,
                                "causa_verdadeira": VERDADE2[r["id"]]["causa"],
                                "kb_verdadeiro": VERDADE2[r["id"]]["kb"]}, ensure_ascii=False) + "\n")
    linhas = []
    for n in sorted({r["rodada"] for r in RESULTADOS2}):
        linhas += linhas_rodada(n) + [""]
    (saida / "tabela.txt").write_text("\n".join(linhas + linhas_dispersao()) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rodadas", type=int, default=3)
    p.add_argument("--pausa", type=int, default=45, help="segundos entre chamados")
    p.add_argument("--formas", default="workflow,agente")
    p.add_argument("--sem-memoria", action="store_true")
    p.add_argument("--casos", default="marco3", help="marco2, marco3 ou ids separados por virgula")
    p.add_argument("--saida", default=None, help="pasta de saida")
    p.add_argument("--continuar", action="store_true",
                   help="rele o rastro salvo, pula o que ja rodou e recupera a memoria de cada rodada")
    a = p.parse_args()
    if a.casos in ("marco2", "marco3"):
        chamados = CHAMADOS2 if a.casos == "marco2" else CHAMADOS3
    else:
        ids = a.casos.split(",")
        chamados = [c for c in CHAMADOS3 if c["id"] in ids]
    padrao = "resultados_marco2" if a.casos == "marco2" else "resultados_marco3"
    saida = pathlib.Path(a.saida or padrao + ("_sem_memoria" if a.sem_memoria else ""))
    RESULTADOS2.clear()
    feitos = set()
    if a.continuar and (saida / "rastro.jsonl").exists():
        for linha in (saida / "rastro.jsonl").read_text(encoding="utf-8").splitlines():
            if linha.strip():
                r = json.loads(linha)
                RESULTADOS2.append(r)
                feitos.add((r["rodada"], r["forma"], r["id"]))
        print(f"Retomando: {len(feitos)} atendimentos ja salvos serao pulados.")

    for n in range(1, a.rodadas + 1):
        for nome in a.formas.split(","):
            memoria = None if a.sem_memoria else Memoria(saida / f"memoria_{nome}_r{n}.json")
            if memoria and not a.continuar:
                memoria.limpar()
            print(f"\n=== rodada {n} | {nome} | memoria {'nao' if memoria is None else 'sim'} ===")
            for chamado in chamados:
                if (n, nome, chamado["id"]) in feitos:
                    continue
                print(f"\n>>> {chamado['id']} ({chamado['usuario']})")
                try:
                    r = FORMAS[nome](chamado, memoria=memoria)
                except Exception as e:
                    erro = f"{type(e).__name__}: {str(e)[:300]}"
                    r = {"forma": nome, "id": chamado["id"], "chamadas_llm": 0, "consultas": 0,
                         "entrada": 0, "saida": 0, "resposta": f"(falha: {erro})", "rastro": [],
                         "usou_memoria": False, "guardrail_disparos": [], "guardrail_final": [],
                         "erro": erro}
                r = registrar2(r, n)
                if memoria is not None and not r.get("erro"):
                    memoria.registrar(chamado["usuario"], chamado["id"], r["rastro"])
                salvar(saida)
                print(f"    LLM {r['chamadas_llm']} | consultas {r['consultas']} | US$ {r['custo_usd']:.6f}"
                      f" | causa {'SIM' if r['causa_ok'] else 'nao'} | KB {'SIM' if r['kb_ok'] else 'nao'}"
                      f" | {r['quadrante']}" + (" | ERRO" if r.get("erro") else ""))
                time.sleep(a.pausa)

    print("\n" + "\n".join(linhas_dispersao()))
    print(f"\nSalvo em {saida}/. Leia as respostas antes de concluir: o avaliador procura termos.")


if __name__ == "__main__":
    main()
