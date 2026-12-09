# Ata de reunião — Equipe 01 — Marco 1

**Presentes:** Daniel Azeredo Seidel, Kamila Pralon, Thiago Viguini
**Ausentes:** nenhum
**Duração:** 1 h

## O que decidimos

- A rota de fraude do workflow passa a buscar as duas políticas de fraude (KB-002, compra presencial com chip e senha, e KB-005, golpe Pix e MED). Motivo: a rota do esboço pedia uma política que não existe na base e voltava vazia; prejudicar a forma barata de propósito enfraqueceria a comparação.
- Os números do `limitacoes.md` do esboço saem do texto: o notebook não tinha nenhuma saída salva, então nada ali estava comprovado. Rodamos de novo com `rodar_benchmark.py`, que grava o rastro.
- O avaliador passa a exigir palavra inteira nos termos curtos: "med" casava dentro de "imediato" e dava acerto falso.
- A primeira rodada perdeu 2 casos do agente por erro 400 da Groq. Guardamos essa rodada em `resultados_rodada1/` como evidência e fazemos uma segunda, a oficial.
- Decisão do Marco 1: workflow como forma principal. Ele acertou causa e encaminhamento em 2 casos, contra 1 do agente, e custou metade.

## O que cada um faz até a próxima

| Quem | O que | Até quando |
|---|---|---|
| Equipe (todos) | Rodar a rodada oficial, subir os arquivos e marcar a tag `marco-1` | Entrega do Marco 1 (feito) |
| Equipe (todos) | Abrir a Issue de revisão por pares do Marco 1 | Após a entrega do Marco 1 |

## Onde travamos

- O avaliador procura termos: marcou acerto do agente no T-205 numa resposta que mandava abrir chargeback, contra a política. Não sabemos ainda como medir o encaminhamento sem ler cada resposta.

## Mudanças de escopo

- Entrou: `testes.py` sem rede e o pacote `aura/`, pedidos no slide 23 da Aula 10.
- Saiu: o `generate_nb.py`, que gerava a versão antiga do notebook.
