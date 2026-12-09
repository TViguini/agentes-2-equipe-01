"""Marco 2: conhecimento externo. A base normativa vira documentos com busca.

No Marco 1 a politica vinha por chave exata (regras_e_politicas("caucao")), e o
agente consultou a base em 0 de 5 casos. Aqui a base e um conjunto de artigos
versionados, e a busca e lexical (BM25), sem biblioteca e sem gastar token.

Por que lexical e nao vetorial: os chamados usam o mesmo vocabulario dos
artigos (caucao, pix, chip, prazo), e a Aula 12 mostrou que um teste que nao
separa alternativas nao autoriza escolher a mais cara. O acerto@k abaixo mede
isso sem chamar API.
"""

import math
import re
import unicodedata

# ---------------------------------------------------------------------
# A BASE NORMATIVA. Tudo sintetico.
# "substituido_por" marca artigo revogado: e a armadilha de versao da Aula 9.
# ---------------------------------------------------------------------

ARTIGOS = [
    {"id": "KB-001", "titulo": "Pre-autorizacao e caucao", "vigente": True,
     "texto": "Hoteis, pousadas e locadoras de veiculos realizam reserva de limite "
              "(pre-autorizacao ou caucao de garantia). O valor aparece provisoriamente "
              "no extrato com status autorizada nao capturada, reduz o limite disponivel, "
              "mas NAO e cobrado na fatura se nao for capturado. Expira automaticamente "
              "em ate 5 dias uteis. Nao cabe estorno nem contestacao de duplicidade: "
              "orientar o cliente a aguardar a liberacao."},
    {"id": "KB-002", "titulo": "Contestacao de compra presencial com chip e senha", "vigente": True,
     "texto": "Transacoes presenciais autenticadas com chip criptografico e senha pessoal "
              "de 4 digitos exigem bloqueio preventivo do cartao fisico e abertura de "
              "analise pericial em 10 dias uteis. Nao ha estorno sumario no primeiro "
              "atendimento e nao se orienta o cliente a negociar com a loja."},
    {"id": "KB-003", "titulo": "Prazo de estorno de compra online cancelada (revisao 2026)",
     "vigente": True,
     "texto": "Apos o cancelamento de compra ou assinatura no site do lojista, o "
              "estabelecimento tem prazo de ate 15 dias uteis para liquidar a devolucao "
              "no adquirente, refletindo em ate 2 faturas. Nao cabe abertura de "
              "chargeback antes desse prazo."},
    {"id": "KB-003-2024", "titulo": "Prazo de estorno de compra online cancelada (versao 2024)",
     "vigente": False, "substituido_por": "KB-003",
     "texto": "Apos o cancelamento de compra ou assinatura no site do lojista, o cliente "
              "deve aguardar 7 dias uteis pelo estorno; passado esse prazo, abrir "
              "chargeback imediatamente."},
    {"id": "KB-004", "titulo": "Cobranca duplicada", "vigente": True,
     "texto": "Quando duas transacoes capturadas possuem mesmo estabelecimento, mesmo "
              "valor e o mesmo NSU, ou intervalo inferior a 2 minutos, trata-se de "
              "duplicidade no envio do lote. O estorno da segunda transacao e feito de "
              "forma imediata. Antes de concluir, confirmar na adquirente que as duas "
              "estao capturadas: autorizacao nao capturada e caucao (KB-001)."},
    {"id": "KB-005", "titulo": "Fraude ou golpe Pix e MED", "vigente": True,
     "texto": "Se o cliente relata transferencia Pix noturna suspeita, com invasao de "
              "conta ou engenharia social, acionar o bloqueio cautelar de seguranca e "
              "protocolar o pedido de MED (Mecanismo Especial de Devolucao) junto ao "
              "Banco Central imediatamente. A devolucao depende da analise da instituicao "
              "recebedora; informar ao cliente o numero do protocolo."},
    {"id": "KB-006", "titulo": "Quando abrir chargeback", "vigente": True,
     "texto": "O chargeback e aberto pela Aura junto a bandeira do cartao quando o "
              "lojista nao devolve apos o prazo da KB-003, ou em compra online nao "
              "reconhecida sem autenticacao 3DS. Nao se aplica a Pix nem a compra "
              "presencial com chip e senha, que segue a KB-002."},
    {"id": "KB-008", "titulo": "Tarifas e anuidade", "vigente": True,
     "texto": "A anuidade do cartao Aura Black e cobrada uma vez por ano. Cartoes Aura Zero "
              "sao isentos de anuidade. Cobranca de anuidade em cartao isento e erro de "
              "cadastro: estornar a tarifa integralmente na proxima fatura e corrigir o produto "
              "no cadastro. O produto contratado consta no historico do cliente."},
    {"id": "KB-007", "titulo": "Limite disponivel e fatura", "vigente": True,
     "texto": "O limite disponivel considera compras capturadas e reservas pendentes. "
              "Divergencia entre limite e fatura costuma vir de pre-autorizacao ainda "
              "nao expirada. Valores reservados nao entram na fatura."},
]

POR_ID = {a["id"]: a for a in ARTIGOS}

# ---------------------------------------------------------------------
# A BUSCA. BM25 sobre palavras normalizadas, com radical curto.
# ---------------------------------------------------------------------

_VAZIAS = set("""a o as os um uma de do da dos das e em no na nos nas por para com sem
que se ao aos ou ate mais mas nao sim foi ser esta estao como meu minha voces voce
hoje ontem isso esse essa ja""".split())


def _normalizar(texto: str) -> str:
    t = unicodedata.normalize("NFKD", (texto or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def _termos(texto: str) -> list:
    palavras = re.findall(r"[a-z0-9]+", _normalizar(texto))
    return [p[:6] for p in palavras if p not in _VAZIAS and len(p) > 1]


class Indice:
    """BM25 classico (k1=1.5, b=0.75) sobre os artigos."""

    def __init__(self, artigos, k1: float = 1.5, b: float = 0.75):
        self.artigos = list(artigos)
        self.k1, self.b = k1, b
        self.docs = [_termos(a["titulo"] + " " + a["texto"]) for a in self.artigos]
        self.media = sum(map(len, self.docs)) / len(self.docs)
        n = len(self.docs)
        df = {}
        for d in self.docs:
            for t in set(d):
                df[t] = df.get(t, 0) + 1
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def pontuar(self, consulta: str) -> list:
        q = _termos(consulta)
        saida = []
        for art, d in zip(self.artigos, self.docs):
            s = 0.0
            for t in set(q):
                f = d.count(t)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (
                        f + self.k1 * (1 - self.b + self.b * len(d) / self.media))
            saida.append((s, art))
        saida.sort(key=lambda x: -x[0])
        return saida

    def buscar(self, consulta: str, k: int = 2, so_vigentes: bool = True) -> list:
        pontos = self.pontuar(consulta)
        if so_vigentes:
            pontos = [p for p in pontos if p[1]["vigente"]]
        return [a for s, a in pontos[:k] if s > 0]


INDICE = Indice(ARTIGOS)


def buscar_politica(pergunta: str, k: int = 2) -> str:
    """Busca na base normativa os artigos vigentes mais relevantes para uma
    pergunta em texto livre. Devolve ate k artigos, cada um com o seu KB."""
    try:
        k = max(1, min(int(k), 3))
    except (TypeError, ValueError):
        k = 2
    achados = INDICE.buscar(pergunta or "", k=k)
    if not achados:
        return "nenhum artigo encontrado para essa pergunta."
    return "\n".join(f"[{a['id']}] {a['titulo']}: {a['texto']}" for a in achados)


def acerto_em_k(consulta: str, kb_certo: str, k: int, so_vigentes: bool = True) -> bool:
    """O artigo certo estava entre os k recuperados? Custo zero (Aula 12)."""
    return kb_certo in [a["id"] for a in INDICE.buscar(consulta, k, so_vigentes)]
