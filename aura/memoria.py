"""Marco 2: memoria por cliente entre atendimentos.

Guarda o FATO, nao a conclusao (Aula 13): o que cada consulta devolveu e quais
artigos foram recuperados. A resposta do atendimento anterior nao entra, para
um erro nao se multiplicar no proximo (Aula 12: a memoria multiplica a
primeira resposta, certa ou errada).

A memoria e pista, nao evidencia: o guardrail de saida reprova a resposta que
nao fez nenhuma consulta nesta trajetoria, mesmo com memoria.
"""

import json
import pathlib
import re

LIMITE_FATOS = 6


class Memoria:
    def __init__(self, arquivo: str | None = None):
        self.arquivo = pathlib.Path(arquivo) if arquivo else None
        self.dados = {}
        if self.arquivo and self.arquivo.exists():
            self.dados = json.loads(self.arquivo.read_text(encoding="utf-8"))

    def lembrar(self, cliente: str) -> str:
        """Texto para o contexto. Vazio se o cliente nunca foi atendido."""
        registros = self.dados.get(cliente, [])
        if not registros:
            return ""
        linhas = ["Atendimentos anteriores deste cliente (fatos consultados; confirme antes de usar):"]
        for r in registros[-2:]:
            linhas.append(f"- {r['chamado']}: " + " | ".join(r["fatos"]))
            if r["artigos"]:
                linhas.append(f"  artigos recuperados: {', '.join(r['artigos'])}")
        return "\n".join(linhas)

    def registrar(self, cliente: str, chamado_id: str, rastro: list) -> None:
        fatos, artigos = [], []
        for p in rastro:
            etapa, saida = p.get("etapa", ""), p.get("saida", "")
            if etapa in ("buscar_politica", "politica"):
                artigos += [a for a in re.findall(r"\[(KB-\d{3})\]", saida)
                            if a not in artigos]
            elif etapa not in ("classificar", "extrair", "ERRO_API", "GUARDRAIL"):
                fatos.append(f"{etapa}: {saida[:140]}")
        self.dados.setdefault(cliente, []).append(
            {"chamado": chamado_id, "fatos": fatos[:LIMITE_FATOS], "artigos": artigos})
        if self.arquivo:
            self.arquivo.parent.mkdir(parents=True, exist_ok=True)
            self.arquivo.write_text(json.dumps(self.dados, ensure_ascii=False, indent=1),
                                    encoding="utf-8")

    def limpar(self) -> None:
        self.dados = {}
