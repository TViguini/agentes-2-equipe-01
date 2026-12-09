# Projeto de Agente — Equipe 01

Repositório da equipe para a disciplina **Tópicos Especiais em Inteligência Artificial — Agentes Inteligentes e suas Aplicações** (IFES Serra, 2026/2).

## Equipe

| Nome | Usuário no GitHub | Laboratórios individuais |
|---|---|---|
| Daniel Azeredo Seidel | [Daniel-Seidel-tech](https://github.com/Daniel-Seidel-tech) | `enc02_daniel_seidel.ipynb` a `enc07_DanielSeidel.ipynb` |
| Kamila Pralon | [kamilapralon](https://github.com/kamilapralon) | `enc02_kamila_pralon.ipynb` a `enc09_kamila.ipynb` |
| Thiago Viguini | [TViguini](https://github.com/TViguini) | `enc02_ThiagoViguini.ipynb` e `enc05_ThiagoViguini.ipynb` |

Os notebooks dos laboratórios ficam na raiz do repositório, um arquivo por integrante. O projeto da equipe (Marcos 1 a 3) está em `aura/` e `docs/`.

## Nosso problema

Triagem de contestações de pagamento na *Aura Pagamentos*, uma fintech fictícia. O analista precisa achar a causa de uma contestação escrita em texto livre, mas as evidências estão espalhadas em cinco consultas.

O Marco 1 compara um *workflow* de rotas fixas com um agente que escolhe as consultas. O Marco 2 acrescenta busca na base normativa, memória entre atendimentos e guardrails. O Marco 3 testa casos fora das rotas e mede a memória. Veja `docs/canvas.md`, `docs/limitacoes.md`, `docs/marco2.md` e `docs/relatorio.md`.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env        # depois edite o .env com sua chave
python testes.py            # autotestes do Marco 1, sem rede e sem gastar token
python rodar_benchmark.py   # rodada das duas formas, cerca de 10 min (usa GROQ_API_KEY)
python testes_marco2.py     # autotestes do Marco 2, sem rede e sem gastar token
python rodar_marco2.py      # Marco 3: 9 casos, 3 rodadas das duas formas, cerca de 55 min
python rodar_marco2.py --casos marco2   # os 7 casos do Marco 2
python rodar_marco2.py --continuar      # retoma uma rodada interrompida
python src/exemplo_chamada.py
```

## Estrutura

```
.env.example          modelo de configuração — copie para .env e preencha
.env                  suas chaves. NUNCA vai para o GitHub (está no .gitignore)
requirements.txt      bibliotecas do projeto
aura/                 Marco 1: mundo sintético, consultas, workflow, agente e medição
aura/*2.py, aura/conhecimento.py, aura/memoria.py, aura/guardrails.py
                      Marco 2: busca na base normativa, memória, guardrails e as duas formas novas
aura/escalonamento.py Marco 3: regra (hipótese) para o workflow passar o caso ao agente
testes_marco2.py      autotestes dos Marcos 2 e 3, sem rede
rodar_marco2.py       rodadas dos Marcos 2 e 3; grava em resultados_marco2/ e resultados_marco3/
testes.py             autotestes do Marco 1, sem rede
rodar_benchmark.py    rodada das duas formas; grava em resultados/
resultados/           tabela e rastro da rodada oficial do Marco 1
resultados_rodada1/   primeira rodada, com as falhas da API
projeto_fintech_contestacoes.ipynb  a mesma lógica, para rodar no Colab
src/llm.py            cliente único de LLM, usado por todo o projeto
src/exemplo_chamada.py  primeira chamada, do Encontro 2
src/membros/<nome>/   sua pasta pessoal — só você edita arquivos aqui
src/agente/           código compartilhado do agente (a partir do Encontro 5)
dados/                dados sintéticos ou anonimizados. Nada confidencial.
docs/canvas.md        canvas de problema da equipe
docs/limitacoes.md    limitações do Marco 1, com rastro
docs/decisoes-enc11.md  inventário de integrações e decisão sobre multiagente (Encontro 11)
docs/marco2.md        o que o Marco 2 acrescentou e os resultados
docs/relatorio.md     relatório final (Marco 3): avaliação, memória, guardrails, limitações e ética
docs/atas/            ata de cada reunião de equipe
evals/                casos de teste do agente (a partir do Encontro 13)
```

## Regra de convivência no repositório

Até o Encontro 7, **cada integrante edita apenas arquivos dentro da própria pasta** em `src/membros/`. Isso evita conflito de edição simultânea, que é o único jeito de git dar dor de cabeça de verdade. A partir do Encontro 7 passamos a usar *branch* e *pull request*, e a regra relaxa.

## Regra de dados — não negociável

Nenhum dado confidencial, pessoal ou proprietário entra neste repositório nem é enviado a API de modelo gratuito. Use dado sintético, público ou anonimizado. Se o seu problema depende de dado sigiloso, fale com o professor: a saída é rodar local com Ollama.

## Entregas

| Marco | Encontro | Como entregar |
|---|---|---|
| Marco 1 | 7 | *tag* `marco-1` no repositório |
| Marco 2 | 12 | *tag* `marco-2` |
| Marco 3 | 18 | *tag* `marco-3` + `docs/relatorio.md` |
