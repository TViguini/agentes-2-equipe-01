# Ata de reunião — Equipe 01 — Marco 3

**Presentes:** Daniel Azeredo Seidel, Kamila Pralon, Thiago Viguini
**Ausentes:** nenhum
**Duração:** 1 h

## O que decidimos

- Entram 2 casos fora das rotas do workflow (T-208, compra online que não é a mais recente; T-209, anuidade em cartão isento). Motivo: o relatório dizia que o agente serviria para esses casos, mas isso não estava medido.
- Entra um guardrail de prazos: reprova a resposta que cita um prazo ausente dos artigos, das consultas e do texto do cliente. Motivo: as duas formas inventaram "estorno em até 48 h".
- Medimos a memória com ablação: os 2 retornos, só no agente, com e sem memória, 3 rodadas de cada lado.
- Conclusão final: depende do caso. Workflow para o que cabe nas rotas (21 de 21, 2,85 vezes mais barato); agente para o que não cabe. Nos 2 casos novos, o workflow inventou a evidência nas 3 rodadas, e o avaliador aprovou.
- A regra de escalonamento entre as formas (`aura/escalonamento.py`) entra no relatório como hipótese, não como resultado, porque foi escrita depois de ver as falhas.
- A apresentação final tem 10 slides para 10 minutos, centrada na virada do Marco 3 (slide 6).

## O que cada um faz até a próxima

| Quem | O que | Até quando |
|---|---|---|
| Equipe (todos) | Subir os arquivos e marcar a tag `marco-3` | Entrega do Marco 3 (feito) |
| Equipe (todos) | Ensaiar a apresentação cronometrando os 10 minutos | Antes da apresentação |
| Equipe (todos) | Abrir a Issue de revisão por pares | Antes da apresentação |

## Onde travamos

- O plano gratuito da Groq esgotou o limite diário no meio da rodada, com esperas de até 11 minutos por chamada. Foi preciso retomar no dia seguinte (`--continuar`).
- O guardrail de prazos leu o horário "03:15h" como prazo de "15 horas" (falso positivo). Corrigido depois da rodada.
- Validar a regra de escalonamento pede casos novos, escritos por quem não viu a regra. Não houve tempo antes da apresentação.

## Mudanças de escopo

- Entrou: KB-008 (tarifas e anuidade) na base normativa, para o caso T-209.
- Ficou fora: rodar o sistema híbrido de ponta a ponta. O custo dele foi estimado com atendimentos já medidos.
