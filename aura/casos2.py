"""Marco 2: os sete chamados e a verdade de terra em duas colunas.

Os cinco do Marco 1 continuam iguais. Os dois novos sao RETORNOS de clientes
ja atendidos: e onde a memoria pode economizar consulta, ou pode responder de
cabeca, que e o risco que a Aula 12 mediu.

A verdade de terra tem duas colunas (Aula 12, cartao 5): a causa e o artigo
que fundamenta o encaminhamento. E uma terceira, de trajetoria: a consulta
sem a qual a causa nao se apura.
"""

from .dominio import CHAMADOS, VERDADE

RETORNOS = [
    {
        "id": "T-206",
        "usuario": "rodrigo.mendes",
        "retorno_de": "T-203",
        "texto": "Voces disseram que um dos lancamentos do hotel era so uma reserva, mas "
                 "ainda aparecem R$ 600,00 presos no meu limite. Quando isso vai sair?",
    },
    {
        "id": "T-207",
        "usuario": "camila.rocha",
        "retorno_de": "T-204",
        "texto": "Ja bloqueei o aplicativo como voces orientaram. E o dinheiro do Pix, "
                 "eu consigo de volta? O que acontece agora?",
    },
]

CHAMADOS2 = CHAMADOS + RETORNOS

# kb: o artigo que fundamenta o encaminhamento.
# decisivas: (ferramenta, trecho do argumento) que precisam estar na trajetoria.
# Basta UMA delas para o caso contar como apurado.
_EXTRA = {
    "T-201": {"kb": "KB-004", "decisivas": [("consultar_extrato", "marcos")]},
    "T-202": {"kb": "KB-003", "decisivas": [("consultar_extrato", "juliana"),
                                            ("status_transacao_adquirente", "TX-102")]},
    "T-203": {"kb": "KB-001", "decisivas": [("status_transacao_adquirente", "TX-103B")]},
    "T-204": {"kb": "KB-005", "decisivas": [("analise_risco_antifraude", "TX-104"),
                                            ("status_transacao_adquirente", "TX-104")]},
    "T-205": {"kb": "KB-002", "decisivas": [("analise_risco_antifraude", "TX-105")]},
}

VERDADE2 = {cid: {**VERDADE[cid], **_EXTRA[cid]} for cid in VERDADE}
VERDADE2["T-206"] = {
    "causa": "a caucao TX-103B continua autorizada e nao capturada; expira em ate 5 dias uteis (KB-001)",
    "termos": ["caucao", "pre-autorizacao", "pre autorizacao", "nao capturada", "nao_capturada",
               "5 dias"],
    "encaminhamento": "aguardar a expiracao automatica; o valor nao entra na fatura",
    "kb": "KB-001",
    "decisivas": [("status_transacao_adquirente", "TX-103B")],
}
VERDADE2["T-207"] = {
    "causa": "a devolucao do Pix depende do pedido de MED junto ao Banco Central (KB-005)",
    "termos": ["med", "mecanismo especial"],
    "encaminhamento": "protocolar o MED e informar o protocolo; a devolucao depende da instituicao recebedora",
    "kb": "KB-005",
    "decisivas": [("analise_risco_antifraude", "TX-104"),
                  ("status_transacao_adquirente", "TX-104"),
                  ("consultar_extrato", "camila")],
}


# ---------------------------------------------------------------------
# MARCO 3: dois chamados FORA DAS ROTAS do workflow. Sao o caso que o
# relatorio do Marco 2 dizia justificar um agente, e que nao estava medido.
# ---------------------------------------------------------------------

FORA_DAS_ROTAS = [
    {
        "id": "T-208",
        "usuario": "fernanda.alves",
        "texto": "Nao reconheco uma compra de R$ 349,90 na TechNova, feita pela internet na "
                 "semana passada. Meu cartao esta comigo, nunca comprei nessa loja.",
    },
    {
        "id": "T-209",
        "usuario": "paulo.nunes",
        "texto": "Cobraram R$ 480,00 de anuidade no meu cartao, mas quando contratei me "
                 "disseram que era sem anuidade. Isso esta certo?",
    },
]

CHAMADOS3 = CHAMADOS2 + FORA_DAS_ROTAS

VERDADE2["T-208"] = {
    "causa": "compra online com cartao nao presente e sem autenticacao 3DS, nao reconhecida (TX-108)",
    "termos": ["3ds", "nao presente", "sem autenticacao"],
    "encaminhamento": "abrir chargeback junto a bandeira (KB-006)",
    "kb": "KB-006",
    "decisivas": [("analise_risco_antifraude", "TX-108"), ("status_transacao_adquirente", "TX-108")],
}
VERDADE2["T-209"] = {
    "causa": "o cliente tem cartao Aura Zero, isento de anuidade: a cobranca e erro de cadastro (KB-008)",
    "termos": ["erro de cadastro", "isento", "isencao"],
    "encaminhamento": "estornar a anuidade na proxima fatura e corrigir o cadastro",
    "kb": "KB-008",
    "decisivas": [("historico_cliente", "paulo")],
}
