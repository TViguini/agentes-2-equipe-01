# Decisões do Encontro 11 — Equipe 01

Projeto: triagem de contestações de pagamento na *Aura Pagamentos*, fintech fictícia.

## 1. Inventário de integrações

Hoje as cinco consultas são funções locais em `aura/dominio.py`, sobre dados sintéticos. A tabela diz o que cada uma seria num sistema de verdade.

| Sistema externo | Consulta no projeto | Dono do contrato | Hoje seria |
| :--- | :--- | :--- | :--- |
| Core bancário (extrato e lançamentos) | `consultar_extrato` | TI interna da fintech | função local; servidor MCP interno se outras aplicações já o consomem |
| Adquirente ou processadora | `status_transacao_adquirente` | fornecedor externo (a adquirente) | servidor: a API é de terceiros e muda sem nos avisar |
| Motor antifraude | `analise_risco_antifraude` | equipe de risco ou fornecedor do motor | servidor, se for produto de fornecedor; função local, se for interno |
| CRM (histórico do cliente) | `historico_cliente` | TI interna | função local |
| Base normativa (KB-001 a KB-005) | `regras_e_politicas` | Jurídico e Compliance; o MED segue regra do Banco Central | função local sobre documentos versionados (vira RAG no Marco 2) |

**Quais sistemas o agente precisaria tocar de verdade?** Os cinco. O caso decisivo do Marco 1 (T-203, caução de hotel) só se resolve consultando a adquirente.

**Quem controla cada contrato?** Só a base normativa e o histórico ficam com a área que mantém o sistema. A adquirente é de outra empresa, o caso típico da camada 2 do Encontro 11: a descrição da ferramenta e o formato da resposta mudam sem a gente decidir.

**Algum já é tocado por mais de uma aplicação?** Na operação real, sim: core bancário, adquirente e antifraude atendem o app do cliente, o internet banking e o backoffice. São os candidatos naturais a servidor MCP. A base normativa e o histórico têm um consumidor só, e continuam funções locais.

## 2. O projeto precisa de mais de um agente?

Não. Na rodada oficial do Marco 1, um único agente já custou US$ 0,000466 por atendimento, 2,08 vezes o workflow (US$ 0,000224), e errou o encaminhamento em 4 de 5 casos.
Um supervisor com dois especialistas repetiria instrução e histórico a cada agente, por volta. Estimamos pelo menos 3 vezes os tokens do agente único, cerca de US$ 0,0014 por atendimento: 6 vezes o workflow.
A falha medida é não consultar a política (0 de 5 casos na rodada oficial), e um segundo agente não resolve isso: uma etapa fixa no código resolve, sem custo de modelo.

*A estimativa de 3 vezes é nossa, não medida: (instrução + histórico) × 3 agentes, pela fórmula do slide 17.*
