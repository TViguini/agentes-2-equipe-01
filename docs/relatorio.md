# Relatório final — Triagem de contestações na Aura Pagamentos

**Tópicos Especiais em IA · Agentes Inteligentes e suas Aplicações · IFES Serra · 2026/2**
**Equipe 01** · Marco 3

## Resumo

Comparamos duas formas de responder contestações de pagamento escritas em texto livre: um *workflow*, em que o Python decide quais consultas fazer, e um agente, em que o modelo decide. As duas usam o mesmo modelo (`openai/gpt-oss-20b`, via Groq), as mesmas consultas, a mesma busca na base normativa e a mesma instrução.

Na avaliação final, com 9 casos, 3 rodadas e leitura humana de todas as 54 respostas:

- **Nos 7 casos que cabem nas rotas,** o workflow acertou 21 de 21, sem variar entre rodadas, e custou 2,85 vezes menos que o agente.
- **Nos 2 casos fora das rotas,** o avaliador automático deu acerto ao workflow nas 6 vezes. A leitura mostrou o contrário: ele nunca consultou o fato decisivo, inventou a evidência e, no caso da anuidade, mandou corrigir o cadastro para o produto errado. O agente apurou e acertou esses dois casos nas 3 rodadas.

**Conclusão:** o workflow é a forma certa para o que cabe nas rotas, e só o agente resolveu o que não cabe. Uma regra de escalonamento que separa os dois grupos funcionou nos 9 casos, mas foi escrita depois de ver as falhas e precisa ser validada com casos novos.

## 1. O problema

Um analista de atendimento precisa descobrir a causa de uma contestação ("cobraram duas vezes", "sumiu meu limite") e indicar o próximo passo correto. As evidências estão espalhadas em cinco fontes: extrato, adquirente, antifraude, histórico do cliente e base normativa. Errar custa dinheiro: estornar uma caução que nunca seria cobrada, ou abrir um chargeback antes do prazo do lojista.

Todos os dados são sintéticos, sem nenhuma pessoa ou sistema real. O canvas está em `docs/canvas.md`.

## 2. Como o projeto evoluiu

| Etapa | O que mudou | O que a medição mostrou |
| :--- | :--- | :--- |
| Marco 1 | Workflow com rotas fixas contra agente com 5 ferramentas; 5 casos | O workflow errou o T-203 (caução), porque nenhuma rota consultava a adquirente. O agente consultou a política em 0 de 5 casos e indicou o próximo passo errado em 4 |
| Encontro 11 | Inventário de integrações e decisão sobre multiagente | Três agentes custariam, por estimativa, cerca de 6 vezes o workflow, sem atacar a falha medida (`docs/decisoes-enc11.md`) |
| Marco 2 | Busca na base normativa, consulta à adquirente, memória e guardrails; 7 casos, 3 rodadas | Workflow com 21/21. Agente com 18/21 e dependente do guardrail para não responder sem consultar (`docs/marco2.md`) |
| Marco 3 | 2 casos fora das rotas, guardrail de prazos, ablação da memória; 9 casos, 3 rodadas | Detalhado nas seções 4 a 6 |

## 3. Arquitetura final

```
chamado em texto livre
   │
   ├── workflow2:  classificar ─► extrair ─► rota fixa de consultas ─► busca na base (com a evidência) ─► redigir
   │                                          (extrato, adquirente, antifraude)
   │
   └── agente2:   o modelo escolhe, volta a volta, entre as mesmas consultas e a mesma busca ─► redigir
   │
   ├── memória por cliente: fatos consultados antes, nunca a resposta anterior
   └── guardrail de saída: reprova a resposta sem consulta de fato, sem artigo citado, com artigo
                           revogado ou não recuperado, ou com prazo que não está em nenhuma fonte
```

Todas as ferramentas são de leitura: nenhuma estorna, bloqueia ou protocola nada. O sistema propõe o encaminhamento, e a ação fica com uma pessoa. Essa é a decisão de menor privilégio da Aula 13.

## 4. Avaliação

### 4.1 O método

- **Verdade de terra em duas colunas**, escrita antes de rodar: a causa e o artigo (KB) que fundamenta o encaminhamento. Há também uma coluna de trajetória: a consulta sem a qual a causa não se apura.
- **Três perguntas separadas** (Aula 12): o sistema apurou? A resposta está certa? O avaliador automático concorda?
- **Três rodadas iguais**, com a dispersão relatada antes da média.
- **Leitura humana** das 54 respostas, porque o avaliador procura termos.
- **Medição sem custo de token** onde foi possível: o acerto@k da busca, a regra de escalonamento e 25 grupos de autotestes sem rede (`testes.py` e `testes_marco2.py`).

### 4.2 Os 9 casos

| Casos | O que testam |
| :--- | :--- |
| T-201 a T-205 | Os casos do Marco 1: duplicidade, prazo do lojista, caução de hotel, Pix na madrugada e compra com chip e senha |
| T-206 e T-207 | Retornos de clientes já atendidos, onde a memória pode ajudar ou atrapalhar |
| T-208 | Compra online sem 3DS que **não** é a mais recente do extrato. A rota de fraude analisa sempre a mais recente |
| T-209 | Anuidade cobrada num cartão isento. A isenção só está no histórico do cliente, que nenhuma rota consulta |

### 4.3 Resultados pelo avaliador

| Forma | Acertos R1 / R2 / R3 | Custo por atendimento | Variação do custo entre rodadas | Tokens por atendimento |
| :--- | :---: | :---: | :---: | :---: |
| Workflow | 9/9 · 9/9 · 9/9 | US$ 0,000275 | 0,3% | 1.664 |
| Agente | 9/9 · 8/9 · 8/9 | US$ 0,000708 | 10,5% | 6.126 |

| Quadrante (Aula 12) | Workflow | Agente |
| :--- | :---: | :---: |
| Apurou e acertou | 21 | 25 |
| **Acertou sem apurar** | **6** | 0 |
| Apurou e errou | 0 | 1 |
| Não apurou e errou | 0 | 1 |

Os 6 "acertou sem apurar" do workflow são todos dos casos T-208 e T-209.

### 4.4 Resultados pela leitura

| Casos | Workflow | Agente |
| :--- | :--- | :--- |
| T-201 a T-207 (21 atendimentos) | 21 certos. No T-205, chama o caso de "clonagem", embora a compra tenha chip e senha; o encaminhamento pela KB-002 está certo | 19 certos. Erros: resposta vazia no T-207 (rodada 2) e prazo da caução atribuído à KB-004 no T-203 (rodada 3) |
| T-208 (3) | Analisou a compra da padaria (risco 9/100) e escreveu "ausência de 3DS na transação": **evidência inventada**. O chargeback veio do texto do cliente | 3 certos: consultou a TX-108 na adquirente e no antifraude |
| T-209 (3) | Afirmou que o cartão "é Aura Black", o contrário do histórico. Em 2 rodadas, mandou **corrigir o cadastro para Aura Black**, o que pioraria o problema | 3 certos: consultou o histórico e achou a isenção |

O avaliador marcou acerto nos 6 atendimentos do workflow em T-208 e T-209 porque as palavras certas estavam na resposta. Só a coluna de trajetória mostrou que a resposta não se apoiava em nada consultado.

### 4.5 Custo

Nos 19 pares em que as duas formas acertaram nos casos das rotas, o agente custou 2,85 vezes o workflow. Em todos os 25 pares com acerto, 2,56 vezes.

Uma combinação dos atendimentos medidos (workflow nos 7 casos das rotas e agente nos 2 fora delas) custaria US$ 0,00282 por rodada: 14% a mais que o workflow puro e 2,2 vezes menos que o agente puro. **É uma estimativa feita com atendimentos já medidos, não uma rodada do sistema híbrido.**

### 4.6 O avaliador também erra

- **Falso positivo, Marco 1:** acerto do agente no T-205 porque a resposta tinha "chip", embora mandasse abrir chargeback, contra a política. Por isso o Marco 2 passou a exigir também o artigo certo.
- **Falso positivo, Marco 3:** os 6 atendimentos do workflow em T-208 e T-209, descritos acima. Exigir o artigo certo não bastou, porque o artigo pode vir do texto do cliente.
- **Erro do próprio guardrail, pego pelos testes:** a primeira versão lia "KB-003-2024" como "KB-003" e deixava passar o artigo revogado. O autoteste falhou antes de qualquer rodada.
- **Falso positivo do guardrail de prazos, pego na leitura:** ele leu o horário "03:15h" como um prazo de "15 horas" e reprovou uma resposta correta (T-204, rodada 3). Corrigido depois da rodada e coberto por teste.

### 4.7 Uma rodada não prova nada

No Marco 2, os acertos do agente foram 5, 6 e 7 de 7 com o mesmo código. No Marco 3, foram 9, 8 e 8 de 9. No Marco 1, a primeira rodada perdeu 2 casos por erro do provedor e a segunda, nenhum. Com uma rodada só, qualquer uma dessas conclusões teria o mesmo apoio.

## 5. A memória

Ablação nos dois retornos, só no agente, com 3 rodadas de cada lado:

| | Com memória | Sem memória |
| :--- | :---: | :---: |
| Acertos | 5/6 | 6/6 |
| Consultas no total | 11 | 15 |
| Custo no total (US$) | 0,004999 | 0,004681 |
| Respostas dadas sem nenhuma consulta de fato (reprovadas pelo guardrail) | 6 | 1 |

A memória reduziu as consultas em 27% e não reduziu o custo: o contexto maior e as respostas reprovadas pelo guardrail comeram a economia. E ela empurrou o agente a responder de cabeça: em todos os 6 retornos com memória, ele tentou responder sem consultar nada do caso.

É o que a Aula 10 previa ("as consultas caem muito, e o custo não cai na mesma proporção") e o alerta da Aula 12 ("a memória multiplica a primeira resposta"). Sem o guardrail, a memória teria posto em produção respostas que não se reproduzem. Com n = 3 por lado, isso é um indício, não uma prova.

## 6. Observabilidade e guardrails

### 6.1 O rastro

Cada atendimento grava o rastro completo em `resultados*/rastro.jsonl`: cada consulta com argumentos e retorno, cada busca com os artigos recuperados, cada disparo do guardrail, os tokens, o tempo e o erro da API, quando houver. A chave da API e os dados pessoais nunca entram no rastro.

O rastro respondeu a perguntas que não existiam quando a medição foi escrita:

- **Por que o T-203 falhou no Marco 1?** A rota de duplicidade nunca chamou a adquirente.
- **De onde veio o "acerto" do workflow no T-208?** Do texto do cliente: a única consulta foi a TX-109, da padaria.
- **O agente consulta a política sozinho?** No Marco 1, em 0 de 5 casos. Nos Marcos 2 e 3, na maioria dos atendimentos, e nos demais depois de reprovado.
- **A memória economiza consulta?** Sim, 27%. Mas não economiza dinheiro (seção 5).

O rastro também permitiu **retomar** a rodada do Marco 3 depois que o limite diário de tokens do provedor acabou no meio. O script relê o que foi salvo e continua de onde parou (`--continuar`).

### 6.2 Os guardrails

| Guardrail | O que fez no Marco 3 |
| :--- | :--- |
| Orçamento (teto de 8 voltas) | Não foi atingido |
| Retorno de ferramenta (marca texto que parece instrução) | Não disparou; testado sem rede com um texto de injeção |
| Saída | 11 atendimentos do agente reprovados uma vez, com 15 motivos: 6 sem consulta de fato (todos nos retornos com memória), 4 sem artigo citado, 2 com artigo não recuperado e 3 com prazo sem fonte, um deles falso positivo (seção 4.6). No workflow, 1 atendimento (um prazo de "24 h") |
| Novas tentativas | Só em erros transitórios do provedor (429, 5xx, saída malformada). No Marco 3, todos os atendimentos terminaram |

**O que o guardrail não pega.** Ele exige "alguma consulta de fato", não a consulta decisiva: o workflow passou por ele no T-208 consultando a transação errada. Saber qual consulta decide cada caso exige a verdade de terra, que o sistema não tem em produção. Ele também não pega o detalhe inventado que coincide com um prazo de outro artigo recuperado. No T-208, em 2 das 3 rodadas, o agente prometeu "prazo de 10 dias úteis", que é da KB-002 (recuperada junto) e não da KB-006.

## 7. Uma proposta: escalar quando a rota não alcança o fato

Nos dois casos fora das rotas, a rota deixou um sinal de que não chegou ao fato:

- **T-209:** a consulta à adquirente devolveu erro, porque a anuidade não passa por ela.
- **T-208:** a rota de fraude analisou a TX-109, mas o termo extraído do chamado ("technova") aponta para a TX-108.

A regra em `aura/escalonamento.py` passa o caso ao agente quando acontece uma dessas duas coisas. Aplicada sem gastar token às 27 respostas do workflow, ela escala T-208 e T-209 nas 3 rodadas e nenhum dos outros 7 casos.

**Limite:** a regra foi escrita depois de ver as falhas, sobre os mesmos 9 casos. Um caso fora das rotas que não deixe nenhum desses dois sinais passaria direto. Validar a regra pede casos novos, escritos por quem não viu a regra.

## 8. Limitações e riscos

**Da avaliação**

- 9 casos, escritos pela equipe com o vocabulário da própria base. São só 2 fora das rotas.
- 3 rodadas, um modelo, um provedor. Os resultados não valem para outro modelo sem rodar tudo de novo (Aula 12, cartão 20).
- O sistema híbrido foi estimado com atendimentos medidos, não rodado.
- A ablação da memória tem 3 rodadas por lado, em 2 casos.

**Da solução**

- **Busca lexical:** não entende negação. A KB-006 ("não se aplica a Pix") aparece antes da KB-005 nas buscas sobre Pix; com k=3 a KB-005 ainda chega à redação.
- **Classificador do workflow:** força uma de três categorias; um relato fora delas cai na rota de duplicidade.
- **Respostas com conteúdo inventado:** prazos e canais ("você receberá um e-mail") que não estão na base. O guardrail de prazos pega parte disso, não tudo.

**Em produção**

- **Contrato de terceiros:** a adquirente e o antifraude seriam sistemas de outras equipes ou fornecedores. Uma mudança no formato da resposta quebraria a rota sem aviso (Aula 11, camada 2).
- **Limite do provedor:** o plano gratuito esgotou o limite diário no meio de uma rodada, com esperas de até 11 minutos por chamada. Um atendimento real não pode esperar isso.
- **Injeção de instrução:** campos livres escritos por terceiros entrariam no contexto como `role: tool`. O guardrail de retorno marca a procedência, mas foi testado com um único padrão.
- **Ação irreversível:** se uma versão futura ganhar ferramentas de escrita (estornar, bloquear, protocolar MED), cada uma precisa de aprovação humana antes da execução (Aula 13).

## 9. Ética, governança e regulação

A disciplina deixou este tema como leitura (Aula 13). No nosso domínio, quatro pontos mudam o projeto:

- **Responsabilidade:** o sistema responde ao cliente, mas a decisão de estornar, negar ou bloquear é da instituição. Por isso as ferramentas são só de leitura, e a resposta cita o artigo que a fundamenta: quem audita consegue ligar cada encaminhamento a uma regra escrita.
- **Dados pessoais:** contestações trazem dados financeiros e pessoais. O projeto usa só dados sintéticos porque o plano gratuito do provedor pode usar o conteúdo enviado. Em produção, isso exige um provedor com contrato de tratamento de dados ou um modelo local, e a anonimização antes do envio.
- **Viés:** o histórico do cliente (score, disputas anteriores) está disponível às duas formas. Uma regra que penalize quem já contestou antes pode negar um direito legítimo. Nas rodadas, nenhuma resposta usou o histórico para negar, mas o risco merece uma regra explícita.
- **Transparência:** a resposta diz a causa, a evidência e o artigo. Ela não diz ao cliente que foi gerada por um modelo. Um sistema real deveria informar isso e oferecer um caminho para atendimento humano.

O caso T-209 mostra por que isso importa: uma resposta fluente, com o artigo certo, mandou "corrigir" o cadastro do cliente para o produto que gera a cobrança indevida. Sem leitura humana e sem rastro, esse erro chegaria ao cliente com a mesma confiança de uma resposta certa.

O enquadramento regulatório (o AI Act europeu e o projeto de lei brasileiro sobre inteligência artificial) não foi estudado em detalhe pela equipe. Fica indicado como próxima leitura, sem conclusão nossa.

## 10. Paralelo com controle e automação

O padrão que funcionou é conhecido em automação: um **supervisório com lógica fixa** (as rotas), alimentado por **leituras de vários sistemas** (as consultas), com **intertravamento** antes da atuação (o guardrail de saída). O modelo de linguagem entra onde a entrada não é estruturada: classificar o relato, extrair o termo e redigir a resposta.

O Marco 3 acrescentou a outra metade do paralelo. Quando a lógica fixa lê o sensor errado (T-208) ou não tem o sensor (T-209), ela produz uma saída plausível e errada. O tratamento clássico é detectar a condição fora do envelope e passar para um nível de supervisão com mais liberdade, que aqui é o agente. A regra de escalonamento da seção 7 é esse detector.

## 11. Conclusão

A pergunta do projeto era se o problema exige um agente ou se um workflow basta. A resposta medida é: **depende do caso, e dá para medir qual é qual.**

- Para os casos que cabem nas rotas, o workflow basta. Acertou 21 de 21 nas 3 rodadas, custou 2,85 vezes menos e não variou.
- Para os casos fora das rotas, o workflow produziu respostas fluentes, com o artigo certo e a evidência inventada, e o avaliador automático as aprovou. O agente apurou e acertou esses casos nas 3 rodadas.
- A memória economizou consultas, não dinheiro, e empurrou o agente a responder sem apurar. O guardrail é o que a torna usável.

A lição que mais se transporta não é sobre agentes: **uma tabela de acertos não basta.** Os maiores erros do projeto passaram pelo avaliador automático e só apareceram na coluna de trajetória e na leitura das respostas.

## Como reproduzir

```bash
pip install -r requirements.txt
cp .env.example .env              # e cole a sua GROQ_API_KEY
python testes.py                  # Marco 1, sem rede
python testes_marco2.py           # Marcos 2 e 3, sem rede
python rodar_benchmark.py         # Marco 1, cerca de 10 min
python rodar_marco2.py --casos marco2    # Marco 2, 7 casos, 3 rodadas
python rodar_marco2.py                   # Marco 3, 9 casos, 3 rodadas, cerca de 55 min
python rodar_marco2.py --sem-memoria --formas agente --casos T-206,T-207   # ablação da memória
python rodar_marco2.py --continuar       # retoma uma rodada interrompida
```

| Entrega | Tag | Documentos | Resultados |
| :--- | :--- | :--- | :--- |
| Marco 1 | `marco-1` | `docs/canvas.md`, `docs/limitacoes.md` | `resultados/`, `resultados_rodada1/` |
| Marco 2 | `marco-2` | `docs/decisoes-enc11.md`, `docs/marco2.md` | `resultados_marco2/` |
| Marco 3 | `marco-3` | este relatório | `resultados_marco3/`, `resultados_marco3_sem_memoria/` |

As rodadas do Marco 2 usaram a versão do código marcada em `marco-2`. O Marco 3 acrescentou a KB-008, os dois casos novos e o guardrail de prazos. Rodar `--casos marco2` com o código atual não reproduz exatamente os números do Marco 2: para isso, use a tag.
