# Ata de reunião — Equipe 01 — Encontro 11 e Marco 2

**Presentes:** Daniel Azeredo Seidel, Kamila Pralon, Thiago Viguini
**Ausentes:** nenhum
**Duração:** 1 h

## O que decidimos

- O projeto não usa multiagente. Um agente único já custou 2,08 vezes o workflow no Marco 1, e três agentes custariam por estimativa cerca de 6 vezes. A falha medida (não consultar a política) se resolve com uma etapa fixa no código, não com outro agente. Registrado em `docs/decisoes-enc11.md`.
- O Marco 2 ataca as duas falhas medidas no Marco 1: a rota de duplicidade passa a consultar a adquirente, e a política passa a vir de uma busca na base (BM25, k=3), feita com a evidência colhida.
- A busca é lexical, não vetorial: os chamados usam o vocabulário dos artigos, e um teste que não separa alternativas não justifica a mais cara (Aula 12).
- A memória guarda o fato consultado, nunca a resposta anterior, para um erro não se multiplicar no atendimento seguinte.
- Entra um guardrail de saída: reprova a resposta sem consulta de fato, sem artigo citado, com artigo revogado ou com artigo não recuperado.
- Rodamos 3 rodadas (Aula 12). Resultado: workflow 21/21, agente 18/21 e 2,5 vezes mais caro. O workflow continua como forma principal.

## O que cada um faz até a próxima

| Quem | O que | Até quando |
|---|---|---|
| Equipe (todos) | Rodar as 3 rodadas, subir os arquivos e marcar a tag `marco-2` | Entrega do Marco 2 (feito) |
| Equipe (todos) | Revisar `docs/marco2.md` e o rascunho do relatório | Antes da apresentação |

## Onde travamos

- A Groq rejeitou a saída do modelo (`output_parse_failed`) em 2 atendimentos do agente, mesmo com 5 tentativas.
- A busca lexical não entende negação: a KB-006 ("não se aplica a Pix") aparece antes da KB-005 nas buscas sobre Pix.
- O efeito da memória quase não foi medido: 2 casos de retorno, sem ablação.

## Mudanças de escopo

- Entraram 2 casos de retorno (T-206 e T-207) para testar a memória.
- Entrou uma versão revogada de artigo (KB-003-2024), para testar se a busca e o guardrail barram política vencida.
