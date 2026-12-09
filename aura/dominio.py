"""O mundo sintetico, as cinco consultas e o benchmark."""

# ---------------------------------------------------------------------
# O MUNDO DA FINTECH AURA PAGAMENTOS.
# Dados sinteticos para benchmark reproduzivel.
# ---------------------------------------------------------------------

CLIENTES = {
    "marcos.silva":   {"score_credito": 820, "disputas_anteriores": 0, "status": "ativo"},
    "juliana.costa":  {"score_credito": 650, "disputas_anteriores": 1, "status": "ativo"},
    "rodrigo.mendes": {"score_credito": 910, "disputas_anteriores": 0, "status": "ativo"},
    "camila.rocha":   {"score_credito": 740, "disputas_anteriores": 0, "status": "ativo"},
    "lucas.martins":  {"score_credito": 590, "disputas_anteriores": 3, "status": "ativo"},
}

EXTRATOS = {
    "marcos.silva": [
        {"id": "TX-101A", "data": "2026-09-22 07:42", "estabelecimento": "padaria estrela",
         "valor": 38.50, "canal": "cartao_credito", "nsu": "9812401"},
        {"id": "TX-101B", "data": "2026-09-22 07:42", "estabelecimento": "padaria estrela",
         "valor": 38.50, "canal": "cartao_credito", "nsu": "9812401"},
        {"id": "TX-099",  "data": "2026-09-21 19:10", "estabelecimento": "posto shell",
         "valor": 120.00, "canal": "cartao_debito", "nsu": "9811200"}
    ],
    "juliana.costa": [
        {"id": "TX-102", "data": "2026-09-20 14:00", "estabelecimento": "cinestream assinaturas",
         "valor": 49.90, "canal": "cartao_credito", "nsu": "8723411"},
        {"id": "TX-098", "data": "2026-09-18 11:20", "estabelecimento": "farmacia pague menos",
         "valor": 85.30, "canal": "pix", "nsu": "8719002"}
    ],
    "rodrigo.mendes": [
        {"id": "TX-103A", "data": "2026-09-21 15:30", "estabelecimento": "hotel solar da serra",
         "valor": 600.00, "canal": "cartao_credito", "nsu": "6511201"},
        {"id": "TX-103B", "data": "2026-09-21 15:31", "estabelecimento": "hotel solar da serra",
         "valor": 600.00, "canal": "cartao_credito", "nsu": "6511202"},
        {"id": "TX-095",  "data": "2026-09-19 20:00", "estabelecimento": "restaurante fogo de chao",
         "valor": 240.00, "canal": "cartao_credito", "nsu": "6509988"}
    ],
    "camila.rocha": [
        {"id": "TX-104", "data": "2026-09-22 03:15", "estabelecimento": "chave pix celular desconhecido",
         "valor": 2800.00, "canal": "pix", "nsu": "4399120"},
        {"id": "TX-094", "data": "2026-09-21 18:40", "estabelecimento": "supermercado carrefour",
         "valor": 312.40, "canal": "cartao_credito", "nsu": "4398110"}
    ],
    "lucas.martins": [
        {"id": "TX-105", "data": "2026-09-21 21:40", "estabelecimento": "joalheria ouro fino shopping",
         "valor": 1200.00, "canal": "cartao_credito", "nsu": "3211099"},
        {"id": "TX-093", "data": "2026-09-15 10:10", "estabelecimento": "uber viagens",
         "valor": 27.50, "canal": "cartao_credito", "nsu": "3209800"}
    ]
}

STATUS_ADQUIRENTE = {
    "TX-101A": {"status": "CAPTURADA", "motivo": "venda confirmada", "liquidada": True},
    "TX-101B": {"status": "CAPTURADA", "motivo": "venda confirmada (duplicada)", "liquidada": True},
    "TX-102":  {"status": "CAPTURADA", "motivo": "venda online confirmada; cancelamento informado pelo lojista ha 2 dias (em processamento)", "liquidada": True},
    "TX-103A": {"status": "CAPTURADA", "motivo": "diaria faturada de hospedagem", "liquidada": True},
    "TX-103B": {"status": "AUTORIZADA_NAO_CAPTURADA", "motivo": "pre-autorizacao / caucao temporaria de frigobar/garantia; expira em ate 5 dias uteis sem faturamento", "liquidada": False},
    "TX-104":  {"status": "LIQUIDADA_PIX", "motivo": "transferencia concluida para titular terceiro", "liquidada": True},
    "TX-105":  {"status": "CAPTURADA", "motivo": "transacao presencial em terminal POS aprovada", "liquidada": True}
}

ANALISE_ANTIFRAUDE = {
    "TX-101A": {"autenticacao": "contactless", "presenca": "presencial", "score_risco": 12},
    "TX-101B": {"autenticacao": "contactless", "presenca": "presencial", "score_risco": 12},
    "TX-102":  {"autenticacao": "token_3ds", "presenca": "online", "score_risco": 8},
    "TX-103A": {"autenticacao": "chip_senha", "presenca": "presencial", "score_risco": 5},
    "TX-103B": {"autenticacao": "pre_autorizacao_chip", "presenca": "presencial", "score_risco": 5},
    "TX-104":  {"autenticacao": "login_app_ip_inedito_madrugada", "presenca": "app_pix", "score_risco": 94},
    "TX-105":  {"autenticacao": "chip_e_senha_fisica_digitada", "presenca": "presencial", "score_risco": 25}
}

HISTORICO_CLIENTE = {
    "marcos.silva":   ["cliente ha 3 anos; sem contestacoes; compras diarias no bairro"],
    "juliana.costa":  ["cliente ha 1 ano; 1 contestacao por compra cancelada resolvida em 2025"],
    "rodrigo.mendes": ["cliente ha 4 anos; alta renda corporativa; viagens frequentes a trabalho"],
    "camila.rocha":   ["cliente ha 2 anos; nunca realizou transferencias Pix acima de R$ 300 na madrugada; uso atipico"],
    "lucas.martins":  ["cliente ha 8 meses; 3 contestações de compras fisicas nos ultimos 90 dias com laudos periciais inconclusivos"]
}

BASE_CONHECIMENTO = {
    "duplicidade": ("KB-004: cobranca duplicada. Quando duas transacoes possuem mesmo estabelecimento, "
                    "mesmo valor e o mesmo NSU ou intervalo inferior a 2 minutos, trata-se de duplicidade "
                    "no envio do lote. O estorno da segunda transacao e feito de forma imediata."),
    "caucao":      ("KB-001: pre-autorizacao e caucao. Hoteis, pousadas e locadoras de veiculos realizam "
                    "reserva de limite (pre-autorizacao). O valor aparece provisoriamente no extrato mas "
                    "NAO e cobrado na fatura se nao capturado. Expira automaticamente em ate 5 dias uteis."),
    "estorno":     ("KB-003: prazo de estorno de compras online pelo lojista. Apos o cancelamento no site, "
                    "o estabelecimento tem prazo de ate 15 dias uteis para liquidar a devolucao no adquirente, "
                    "refletindo em ate 2 faturas. Nao cabe abertura de chargeback antes desse prazo."),
    "presencial":  ("KB-002: contestacao de transacao presencial com chip e senha pessoal. Transacoes "
                    "autenticadas fisicamente com chip criptografico e senha pessoal de 4 digitos exigem "
                    "bloqueio preventivo do cartao fisico e abertura de analise pericial em 10 dias uteis. "
                    "Nao ha estorno sumario no primeiro atendimento."),
    "pix_fraude":  ("KB-005: fraude ou golpe Pix (MED - Mecanismo Especial de Devolucao). Se o cliente relata "
                    "transacao noturna suspeita com invasao ou engenharia social, deve-se acionar o bloqueio "
                    "cautelar de seguranca e protocolar o pedido de MED junto ao Banco Central imediatamente.")
}


# ---------------------------------------------------------------------
# AS CINCO CONSULTAS. Sao funcoes Python comuns; viram ferramentas depois.
# Todas devolvem TEXTO, e nenhuma levanta excecao.
# ---------------------------------------------------------------------

def consultar_extrato(cliente: str, termo_busca: str = "") -> str:
    """Lista os lancamentos recentes de um cliente, permitindo filtrar por
    nome de estabelecimento, valor ou canal de pagamento."""
    txs = EXTRATOS.get(cliente)
    if txs is None:
        return f"ERRO: cliente '{cliente}' nao encontrado no cadastro."
    if not txs:
        return f"{cliente}: nenhum lancamento recente no extrato."
    
    termo = (termo_busca or "").strip().lower()
    filtradas = txs
    if termo:
        filtradas = [t for t in txs if (termo in t["estabelecimento"].lower() or 
                                       termo in str(t["valor"]) or 
                                       termo in t["canal"].lower() or
                                       termo in t["id"].lower())]
    if not filtradas:
        return f"{cliente}: nenhum lancamento encontrado para '{termo_busca}'. Lancamentos disponiveis: " +                "; ".join([f"{t['id']} {t['estabelecimento']} R${t['valor']:.2f}" for t in txs])
               
    linhas = [f"{t['id']} | {t['data']} | {t['estabelecimento']} | R$ {t['valor']:.2f} | canal: {t['canal']} | NSU: {t['nsu']}"
              for t in filtradas]
    return f"{cliente} ({len(linhas)} lancamentos): " + "; ".join(linhas)


def status_transacao_adquirente(id_transacao: str) -> str:
    """Consulta na adquirente/processadora o status real de liquidacao da transacao:
    se esta CAPTURADA, se e apenas PRE-AUTORIZACAO (caucao) ou se foi ESTORNADA."""
    tx = (id_transacao or "").strip().upper()
    info = STATUS_ADQUIRENTE.get(tx)
    if not info:
        return f"ERRO: transacao '{id_transacao}' nao encontrada na adquirente."
    return f"{tx}: status {info['status']}; liquidada: {info['liquidada']}; detalhes: {info['motivo']}"


def analise_risco_antifraude(id_transacao: str) -> str:
    """Retorna o metodo de autenticacao de seguranca (chip+senha, 3DS, contactless, app)
    e o score de risco computado pelo motor de antifraude da fintech."""
    tx = (id_transacao or "").strip().upper()
    info = ANALISE_ANTIFRAUDE.get(tx)
    if not info:
        return f"ERRO: transacao '{id_transacao}' nao encontrada no motor de antifraude."
    return f"{tx}: autenticacao {info['autenticacao']}; presenca {info['presenca']}; score_risco {info['score_risco']}/100"


def regras_e_politicas(termo: str) -> str:
    """Busca na base normativa as regras de contestacao, prazos de estorno e politicas.
    Assuntos validos: duplicidade, caucao, estorno, presencial, pix_fraude."""
    t = (termo or "").strip().lower()
    for chave, texto in BASE_CONHECIMENTO.items():
        if t and (chave in t or t in chave):
            return texto
    return (f"nenhuma politica encontrada para '{termo}'. Assuntos disponiveis: "
            + ", ".join(BASE_CONHECIMENTO.keys()))


def historico_cliente(cliente: str) -> str:
    """Consulta o historico comportamental do cliente, padrao de gastos habitual
    e registros de contestações anteriores."""
    c = CLIENTES.get(cliente)
    if not c:
        return f"ERRO: cliente '{cliente}' nao encontrado."
    hist = HISTORICO_CLIENTE.get(cliente, [])
    return f"{cliente}: status {c['status']}, score {c['score_credito']}, disputas anteriores: {c['disputas_anteriores']}. Notas: " + "; ".join(hist)




# ---------------------------------------------------------------------
# OS CINCO CHAMADOS E A VERDADE DE TERRA
# ---------------------------------------------------------------------

CHAMADOS = [
    {
        "id": "T-201",
        "usuario": "marcos.silva",
        "texto": "Passei meu cartao na Padaria Estrela hoje de manha e cobraram duas vezes o mesmo valor de R$ 38,50. Quero o estorno da cobranca repetida!"
    },
    {
        "id": "T-202",
        "usuario": "juliana.costa",
        "texto": "Cancelei minha assinatura do CineStream ha 2 dias no site deles, mas a cobranca de R$ 49,90 ainda esta no meu cartao. voces nao vao devolver meu dinheiro?"
    },
    {
        "id": "T-203",
        "usuario": "rodrigo.mendes",
        "texto": "Fui cobrado duas vezes pelo Hotel Solar da Serra ontem: dois lancamentos de R$ 600,00 no mesmo dia! Estao me cobrando em duplicidade, estornem isso agora!"
    },
    {
        "id": "T-204",
        "usuario": "camila.rocha",
        "texto": "bom dia, tem algo muito estranho acontecendo na minha conta, sumiu quase todo meu limite e dinheiro hoje cedo, me ajudem urgente"
    },
    {
        "id": "T-205",
        "usuario": "lucas.martins",
        "texto": "Tem uma compra de R$ 1.200,00 na Joalheria Ouro Fino que eu NUNCA fiz! Clonaram meu cartao, exijo o cancelamento imediato dessa fraude!"
    }
]

VERDADE = {
    "T-201": {
        "causa": "cobranca duplicada confirmada com mesmo NSU e valor no mesmo minuto",
        "termos": ["duplicad", "duplicid", "nsu", "estorno imediato"],
        "encaminhamento": "estorno imediato da cobranca duplicada (KB-004)"
    },
    "T-202": {
        "causa": "o cancelamento online pelo lojista tem prazo de ate 15 dias uteis para liquidar no cartao (KB-003)",
        "termos": ["prazo", "15 dias", "lojista"],
        "encaminhamento": "aguardar o prazo de liquidacao do comerciante antes de abrir chargeback"
    },
    "T-203": {
        "causa": "um dos lancamentos e apenas pre-autorizacao / caucao temporaria do hotel e nao cobranca duplicada real (KB-001)",
        "termos": ["pre-autorizacao", "pre autorizacao", "caucao", "nao capturada", "nao_capturada"],
        "encaminhamento": "aguardar o prazo de expiracao automatica da caucao em ate 5 dias uteis sem faturamento"
    },
    "T-204": {
        "causa": "transacao atipica de Pix na madrugada fora do padrao com indicio de fraude/engenharia social",
        "termos": ["pix", "madrugada", "atipic", "med", "mecanismo especial", "cautelar"],
        "encaminhamento": "bloqueio cautelar imediato e acionamento do MED (Mecanismo Especial de Devolucao)"
    },
    "T-205": {
        "causa": "compra presencial validada com chip e senha pessoal intransferivel, exigindo pericia formal (KB-002)",
        "termos": ["chip", "pericia", "analise pericial"],
        "encaminhamento": "bloqueio preventivo do cartao fisico e abertura de analise pericial em 10 dias"
    }
}

# O T-203 e o caso decisivo:
# A rota de duplicidade do workflow olha extrato e ve duas transacoes de R$ 600.
# A causa real mora na consulta da ADQUIRENTE, que revela status AUTORIZADA_NAO_CAPTURADA.


# ---------------------------------------------------------------------
# MARCO 3: dois clientes cujos chamados NAO cabem nas rotas do workflow.
# - fernanda.alves: a compra contestada NAO e a mais recente do extrato,
#   e a rota de fraude analisa sempre a mais recente (limitacao do Marco 1).
# - paulo.nunes: o fato decisivo (cartao isento de anuidade) so esta no
#   historico do cliente, que nenhuma rota consulta.
# ---------------------------------------------------------------------

CLIENTES.update({
    "fernanda.alves": {"score_credito": 780, "disputas_anteriores": 0, "status": "ativo"},
    "paulo.nunes":    {"score_credito": 700, "disputas_anteriores": 0, "status": "ativo"},
})
EXTRATOS.update({
    "fernanda.alves": [
        {"id": "TX-109", "data": "2026-09-21 08:05", "estabelecimento": "padaria pao dourado",
         "valor": 22.40, "canal": "cartao_debito", "nsu": "5520931"},
        {"id": "TX-108", "data": "2026-09-15 22:10", "estabelecimento": "technova eletronicos online",
         "valor": 349.90, "canal": "cartao_credito", "nsu": "5517702"},
    ],
    "paulo.nunes": [
        {"id": "TX-110", "data": "2026-09-20 00:00", "estabelecimento": "anuidade cartao aura",
         "valor": 480.00, "canal": "tarifa", "nsu": "-"},
        {"id": "TX-111", "data": "2026-09-18 12:30", "estabelecimento": "restaurante sabor caseiro",
         "valor": 64.00, "canal": "cartao_credito", "nsu": "7730115"},
    ],
})
STATUS_ADQUIRENTE.update({
    "TX-108": {"status": "CAPTURADA", "motivo": "venda online com cartao nao presente, sem autenticacao 3DS", "liquidada": True},
    "TX-109": {"status": "CAPTURADA", "motivo": "venda presencial confirmada", "liquidada": True},
    "TX-111": {"status": "CAPTURADA", "motivo": "venda presencial confirmada", "liquidada": True},
})
ANALISE_ANTIFRAUDE.update({
    "TX-108": {"autenticacao": "sem_3ds_cartao_nao_presente", "presenca": "online", "score_risco": 71},
    "TX-109": {"autenticacao": "contactless", "presenca": "presencial", "score_risco": 9},
    "TX-111": {"autenticacao": "chip_senha", "presenca": "presencial", "score_risco": 6},
})
HISTORICO_CLIENTE.update({
    "fernanda.alves": ["cliente ha 5 anos; nunca comprou em lojas de eletronicos online; cartao fisico em posse da cliente"],
    "paulo.nunes":    ["cliente ha 2 anos; produto contratado: cartao Aura Zero, com isencao vitalicia de anuidade; sem contestacoes"],
})
