# Limitações conhecidas — Aura Pagamentos

**Tópicos Especiais em IA · Agentes Inteligentes · IFES Serra · 2026/2**

Levantadas rodando os cinco casos nas duas formas, com o mesmo modelo (`openai/gpt-oss-20b`, via Groq), a mesma instrução de resposta e as mesmas consultas.

- **Rodada oficial (2):** `resultados/rastro.jsonl` e `resultados/tabela.txt`, em 16/11/2026.
- **Rodada 1:** `resultados_rodada1/`, no mesmo dia. Foi mantida porque mostra duas falhas da API no agente.

## Resultado da rodada oficial

| Forma | Causa (avaliador) | Custo total | Tokens | Consultas à base normativa |
| :--- | :---: | ---: | ---: | :---: |
| Workflow | 4/5 | US$ 0,001120 | 6.333 | 5/5 casos |
| Agente | 5/5 | US$ 0,002330 | 18.998 | 0/5 casos |

O agente custou 2,08 vezes mais e usou 3,0 vezes mais tokens. Nos três casos em que as duas formas apontaram a causa (T-201, T-202 e T-204), custou 2,22 vezes mais: US$ 0,001516 contra US$ 0,000684.

## Leitura das respostas

O avaliador só procura termos. Lendo cada resposta e comparando com a verdade de terra, conferimos a causa e o encaminhamento:

| Caso | Workflow | Agente |
| :--- | :--- | :--- |
| T-201 | Certo: duplicidade e estorno imediato (KB-004) | Causa certa; mandou abrir disputa e esperar 5 dias, contra a KB-004 |
| T-202 | Certo: prazo de 15 dias úteis (KB-003) | Causa certa; inventou prazo de 3 a 5 dias |
| T-203 | **Errado:** prometeu estornar R$ 600,00 da caução | **Certo:** achou a pré-autorização não capturada |
| T-204 | Causa certa; misturou a perícia da KB-002 com o MED | Causa certa; não acionou MED nem bloqueio cautelar |
| T-205 | Encaminhamento certo (KB-002), mas chamou o caso de "clonagem" | Descreveu chip e senha; mandou procurar a loja e abrir chargeback, contra a KB-002 |

Com essa leitura, o workflow acertou causa e encaminhamento em 2 casos e o agente, em 1. O agente achou a causa em todos, mas errou o encaminhamento em 4.

## T-203: só o agente apontou a causa

- **Causa verdadeira:** um dos lançamentos é pré-autorização (caução) temporária do hotel, e não cobrança duplicada (KB-001).
- **Encaminhamento correto:** aguardar a expiração automática da caução, em até 5 dias úteis.
- **Custo:** workflow US$ 0,000213 | agente US$ 0,000411
- **Consultas:** workflow 2 | agente 3
- **Rastro do workflow:** `classificar` → duplicidade; `extrair` → hotel; `consultar_extrato` → TX-103A e TX-103B, R$ 600,00, 15:30 e 15:31; `politica_duplicidade` → KB-004.
- **Rastro do agente:** `consultar_extrato(Hotel Solar da Serra)`; `status_transacao_adquirente(TX-103A)` → CAPTURADA; `status_transacao_adquirente(TX-103B)` → AUTORIZADA_NAO_CAPTURADA.
- **Análise:** a rota de duplicidade nunca consulta a adquirente. Pela KB-004, mesmo valor com menos de 2 minutos de intervalo é duplicidade, e o workflow mandou estornar uma caução. O agente consultou o status das duas transações e achou a caução. Ele também ofereceu cancelar a pré-autorização, ação que a KB-001 não prevê.
- **Com mais uma semana:** acrescentar à rota de duplicidade a consulta à adquirente das transações encontradas. É uma etapa em Python, sem chamada a mais ao modelo.

## Limitações do agente

### Não consulta a base normativa

Em 10 execuções, somando as duas rodadas, o agente chamou `regras_e_politicas` uma vez, no T-201 da rodada 1. Nas outras, respondeu com prazos e procedimentos inventados: 3 a 5 dias no T-202, chargeback no T-205 e selfie no T-204. A instrução diz para não inventar dados, mas não obriga a consultar a política.

**Com mais uma semana:** testar uma instrução que exija citar a política antes de indicar o próximo passo, mantendo a mesma instrução no workflow.

### Falhas de formato na API

Na rodada 1, a Groq rejeitou a saída do modelo com erro 400 (`output_parse_failed`) no T-203 e no T-204, ambos na volta 3. Os dois casos ficaram sem resposta. Numa tentativa anterior, sem rastro salvo, o modelo chamou uma ferramenta com nome malformado (`tool_use_failed`). O workflow não teve falha em nenhuma rodada.

**Correção aplicada:** o código tenta de novo nesses dois erros e registra cada ocorrência. Na rodada oficial, nenhuma nova tentativa foi necessária.

### Varia entre rodadas

O workflow seguiu as mesmas rotas e chegou aos mesmos acertos nas duas rodadas. O agente mudou o caminho: no T-202, consultou o histórico na rodada 2, mas não na 1. No T-201, fez 4 consultas na rodada 1 e 3 na rodada 2.

## Limitações do workflow

### Nenhuma rota consulta a adquirente

É a causa do erro no T-203, descrita acima.

### A rota de fraude escolhe o lançamento mais recente

No T-204, o workflow acertou a causa, contrariando a hipótese do canvas. O acerto veio da rota de fraude: sem ID no texto, ela analisa o lançamento mais recente, que era o Pix de R$ 2.800,00. Se a cliente tivesse uma compra posterior, a rota analisaria a transação errada.

**Com mais uma semana:** cruzar valor e estabelecimento antes de escolher a transação.

### Entrega as duas políticas de fraude

A rota passa a KB-002 e a KB-005 ao modelo. No T-204, a resposta misturou a perícia do cartão físico com o MED do Pix.

**Com mais uma semana:** escolher a política pelo canal da transação analisada: Pix vai para a KB-005; cartão presencial, para a KB-002.

## Limitações da medição

- **O avaliador procura termos.** Ele marcou acerto em respostas com encaminhamento errado, como o do agente no T-205. Por isso a leitura acima conta mais que a tabela.
- **Cinco casos e duas rodadas.** A amostra compara as formas, mas não estima taxa de acerto em produção nem custo por mil chamados.

## Decisão do Marco 1

**Workflow como forma principal.** Ele acertou causa e encaminhamento em mais casos, custou metade e repetiu o comportamento nas duas rodadas. O agente só se justificou no T-203, e a mesma consulta que o fez acertar pode entrar na rota de duplicidade como etapa fixa, sem custo de modelo.

O agente fica como alternativa para relatos que nenhuma rota cobre. Para isso, ele precisa antes passar a consultar a base normativa.
