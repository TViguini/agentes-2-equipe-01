# Marco 2 — Agente integrado, com memória e conhecimento externo

**Tópicos Especiais em IA · Agentes Inteligentes · IFES Serra · 2026/2**

O Marco 1 mostrou duas falhas medidas: nenhuma rota do workflow consultava a adquirente (erro no T-203), e o agente não consultou a base de políticas em nenhum dos 5 casos (inventou prazos e procedimentos). O Marco 2 ataca as duas e acrescenta memória entre atendimentos. O código do Marco 1 ficou intacto, e as duas versões convivem no repositório.

## O que entrou

| Peça | Arquivo | O que faz |
| :--- | :--- | :--- |
| Conhecimento externo | `aura/conhecimento.py` | Base normativa com 8 artigos versionados e busca lexical (BM25), sem biblioteca e sem custo de token |
| Integração | `aura/workflow2.py` | As rotas de duplicidade e estorno consultam a adquirente de cada lançamento encontrado |
| Memória | `aura/memoria.py` | Guarda por cliente os fatos consultados e os artigos recuperados, não a resposta |
| Guardrails | `aura/guardrails.py` | Saída: reprova a resposta sem consulta de fato, sem artigo citado, com artigo revogado ou não recuperado. Retorno: marca texto de ferramenta que parece instrução |
| Agente | `aura/agente2.py` | As mesmas consultas, com `buscar_politica` no lugar de `regras_e_politicas` |
| Casos | `aura/casos2.py` | Os 5 chamados do Marco 1 e 2 retornos de clientes já atendidos (T-206 e T-207) |
| Avaliação | `aura/medicao2.py` | Causa, artigo certo, trajetória e os quatro quadrantes da Aula 12 |
| Rodada | `rodar_marco2.py` | 3 rodadas das duas formas, com tabela por rodada e dispersão |
| Testes | `testes_marco2.py` | 12 grupos de testes sem rede |

As duas formas continuam com o mesmo modelo, as mesmas consultas, a mesma busca, a mesma memória e a mesma instrução. A instrução ganhou uma frase, igual nas duas: citar o artigo (KB) que fundamenta o próximo passo. Como a instrução mudou, tudo foi rodado de novo (Aula 12, cartão 20).

## Decisões de projeto

**Busca lexical, e não vetorial.** Os chamados usam o vocabulário dos artigos (caução, Pix, chip, prazo). A Aula 12 lembra que um teste que não separa alternativas não autoriza escolher a mais cara.

**A busca vem depois das consultas.** Medido sem gastar token, com `acerto_em_k`:

| Consulta à base | acerto@1 | acerto@3 |
| :--- | :---: | :---: |
| Só o texto do cliente | 2/7 | 5/7 |
| Texto + evidência colhida | 5/7 | 7/7 |

A evidência das consultas (status `AUTORIZADA_NAO_CAPTURADA`, `app_pix`, `chip_e_senha`) é o que aponta o artigo certo. Por isso as duas formas recebem 3 artigos (k=3).

**A armadilha da negação.** A KB-006 diz que o chargeback "não se aplica a Pix". O BM25 conta a palavra "Pix" e não entende o "não": no T-207, a KB-006 vem antes da KB-005. Com k=3 a KB-005 chega à redação, mas cabe ao modelo escolher a certa. Fica registrado como limitação.

**Artigo revogado fora da busca.** A KB-003-2024 (prazo de 7 dias, depois chargeback) continua na base, como estaria num sistema real, mas a busca só devolve artigos vigentes. O guardrail reprova a resposta que citar a versão revogada.

**Memória guarda fato, não conclusão.** A resposta do atendimento anterior não entra na memória, para um erro não se multiplicar no próximo (Aula 12). A memória é pista: o guardrail reprova a resposta que não fez nenhuma consulta nesta trajetória, mesmo com memória.

**Multiagente: não.** Justificativa com números em `docs/decisoes-enc11.md`.

## Resultados

Três rodadas iguais em 08/12/2026, com `python rodar_marco2.py`: 7 chamados, duas formas, memória ligada, modelo `openai/gpt-oss-20b`. Os rastros estão em `resultados_marco2/rastro.jsonl`, e a tabela por rodada, em `resultados_marco2/tabela.txt`. Acerto aqui exige as duas colunas da verdade de terra: a causa e o artigo (KB) certo citado.

### Dispersão (Aula 12: antes da média)

| Forma | Acertos R1 / R2 / R3 | Custo por rodada (US$) | Chamadas ao modelo por rodada | Falhas da API |
| :--- | :---: | :---: | :---: | :---: |
| Workflow | 7/7 · 7/7 · 7/7 | 0,001913 a 0,001946 | 21 · 21 · 21 | 0 |
| Agente | 5/7 · 6/7 · 7/7 | 0,003611 a 0,005134 | 32 · 37 · 35 | 2 casos perdidos |

O workflow não variou: as mesmas rotas, os mesmos acertos e o custo com 1,7% de diferença entre rodadas. O agente variou nos acertos e no custo, que oscilou 42% entre a rodada mais barata e a mais cara. A rodada 1 saiu mais barata em parte porque 2 casos pararam cedo por falha da API.

**Custo nos casos em que as duas formas acertaram** (18 pares, regra 3 da Aula 12): o agente custou US$ 0,012182 e o workflow, US$ 0,004872, ou seja, 2,50 vezes mais. Por atendimento, o workflow saiu a US$ 0,000276 e o agente, a US$ 0,000687 (média dos 19 atendimentos sem falha).

### Os quatro quadrantes

| | Acertou | Errou |
| :--- | :---: | :---: |
| **Apurou** | workflow 21 · agente 18 | agente 1 |
| **Não apurou** | 0 | agente 2 |

Nenhuma resposta caiu em "acertou sem apurar". Esse resultado veio do guardrail, como mostra a próxima seção.

### O que o guardrail fez

O guardrail de saída disparou 9 vezes no agente e nenhuma no workflow.

- **"Nenhuma consulta de fato" (4 vezes):** T-207 nas 3 rodadas e T-206 na rodada 2. São os retornos de clientes: o agente leu a memória, buscou a política e respondeu sem consultar nada do caso. É o quadrante perigoso da Aula 12. Reprovado, ele consultou o extrato e a adquirente e acertou em 3 das 4 vezes. Na quarta (T-207, rodada 2), devolveu uma resposta vazia.
- **"Não cita o artigo" (5 vezes):** T-201 nas 3 rodadas e T-203 nas rodadas 2 e 3. O agente respondeu antes de buscar a política. Reprovado, buscou e citou.

Sem guardrail, o agente teria buscado a política antes de responder em 14 de 19 atendimentos. No Marco 1, com a política por chave fixa, foram 0 de 5.

### A memória

O workflow usou a memória nos 6 retornos, mas a rota fixa consulta tudo de novo, então a memória não economizou consulta. No agente, o T-206 da rodada 3 consultou direto a TX-103B, que estava na memória: fez 1 consulta, contra 3 no T-203 original. Na rodada 1 a memória do T-206 ficou vazia, porque o T-203 tinha falhado na API.

É pouco para afirmar que a memória vale a pena: são 3 observações por retorno, e não rodamos a ablação sem memória (`python rodar_marco2.py --sem-memoria`).

### Leitura das respostas

O avaliador procura termos e KBs. Lendo as 42 respostas:

- **Workflow:** o encaminhamento ficou certo nos 7 casos e nas 3 rodadas. No T-205, as três respostas chamam o caso de "clonagem do cartão", embora a compra tenha chip e senha. O encaminhamento (bloqueio e perícia pela KB-002) está certo, mas a causa está mal formulada, como já acontecia no Marco 1.
- **Agente:** no T-203, rodada 3, ele atribuiu o prazo de 5 dias da caução à KB-004, que trata de duplicidade, e não à KB-001. O avaliador contou acerto porque a KB-001 também foi citada.
- **As duas formas inventam detalhes que não estão na base:** "estorno em até 48 h" (agente, T-201), "você receberá um e-mail" (T-204 e T-205). O guardrail confere a forma, não o conteúdo. É o "erro mudo" da Aula 13.

### Falhas da API

A Groq rejeitou a saída do modelo (`output_parse_failed`) 10 vezes, todas no agente. Em 2 casos a nova tentativa resolveu. Em outros 2 (T-203 e T-206, rodada 1), as 5 tentativas falharam e o caso ficou sem resposta. O workflow não teve nenhuma falha, porque não pede ferramentas ao modelo.

## Comparação com o Marco 1

| | Marco 1 | Marco 2 |
| :--- | :---: | :---: |
| Workflow: acerto | 4/5 (só causa) | 21/21 (causa e KB) |
| Agente: acerto | 5/5 pela tabela, 1/5 lido à mão | 18/21 (causa e KB) |
| Agente consultou a política | 0/5 | 14/19 sem ajuda, 19/19 com guardrail |
| Custo por atendimento: workflow | US$ 0,000224 | US$ 0,000276 |
| Custo por atendimento: agente | US$ 0,000466 | US$ 0,000687 |

A instrução, os casos e o avaliador mudaram entre os marcos, então a tabela compara versões do projeto e não um experimento controlado.

## Decisão do Marco 2

**O workflow continua como forma principal.** Acertou 21 de 21 atendimentos, repetiu o comportamento nas 3 rodadas, não teve falha de API e custou 2,5 vezes menos que o agente nos casos em que os dois acertaram. As três peças que o fizeram acertar o T-203 (consulta à adquirente, busca com evidência e guardrail) são etapas em Python, sem custo de modelo.

O agente melhorou, mas segue mais caro, menos estável e dependente do guardrail para não responder de cabeça nos retornos.

## Limitações do Marco 2

- **Busca lexical e negação:** a KB-006 ("não se aplica a Pix") aparece antes da KB-005 nas buscas sobre Pix. Com k=3 a KB-005 chega à redação, mas um corpus maior pede busca híbrida ou filtro por canal.
- **Guardrail confere forma:** ele não pega detalhe inventado nem artigo citado para o fim errado.
- **Memória pouco medida:** 2 casos de retorno, 3 rodadas, sem ablação.
- **Casos escritos pela equipe:** 7 casos, com o vocabulário da própria base. O 7/7 do workflow mede a cobertura das rotas, não a robustez a relatos fora delas.
- **Variação do provedor:** 2 de 21 atendimentos do agente perdidos por erro de formato do provedor, mesmo com 5 tentativas.
