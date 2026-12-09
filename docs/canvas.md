# Canvas de Problema — Equipe 01

**Projeto:** triagem de contestações de pagamento na *Aura Pagamentos*, uma fintech fictícia de cartões e conta digital.

---

## 1. O problema em uma frase

> Hoje, o analista de atendimento da fintech precisa descobrir a causa de uma contestação escrita em texto livre, mas as evidências estão espalhadas em cinco consultas, o que causa estornos indevidos ou disputas abertas sem necessidade.

## 2. Quem sofre com isso

- **Cliente:** espera uma resposta e pode receber a errada, como ver uma caução tratada como cobrança em dobro.
- **Analista de nível 1:** abre cinco fontes para cada chamado e decide sob pressão.
- **Fintech:** paga por estornos indevidos e por chargebacks abertos antes do prazo.

## 3. Como se resolve hoje

No cenário modelado, o analista consulta à mão o extrato, a adquirente, o antifraude, o histórico do cliente e a base de políticas, e então redige a resposta. A qualidade depende de ele lembrar de abrir a fonte certa.

## 4. PEAS

| | Preencha |
|---|---|
| **P**erformance — como se mede sucesso, de forma verificável | A resposta aponta a causa da verdade de terra e o encaminhamento da política certa; custo em US$ por chamado; consultas feitas |
| **E**nvironment — sobre que dados, sistemas e documentos opera | Extrato, status na adquirente, análise antifraude, histórico do cliente e base normativa KB-001 a KB-005, todos sintéticos |
| **A**ctuators — que ações o agente pode executar | Cinco consultas, todas só de leitura, e a redação de uma resposta de até 6 linhas. Não executa estorno nem bloqueio |
| **S**ensors — o que ele recebe como entrada | O texto livre do chamado e o usuário que o abriu |

## 5. Dados — a seção decisiva

| Pergunta | Resposta |
|---|---|
| Que dados são necessários? | Extratos, status na adquirente, autenticação e score antifraude, histórico do cliente e políticas de contestação |
| Você **já tem acesso**, ou supõe que terá? | Já temos: o mundo foi criado pela equipe em `aura/dominio.py` |
| Formato e volume aproximado | Dicionários Python: 5 clientes, 12 lançamentos, 7 registros na adquirente e 5 políticas |
| Há informação confidencial, pessoal ou proprietária? | Não. Nomes, transações e políticas são inventados |
| Se houver: anonimizar, gerar sintético ou rodar em Ollama local? | Não se aplica: tudo é sintético |

## 6. Por que isso precisa de um agente

- [ ] O número de caminhos possíveis é grande ou desconhecido de antemão
- [x] Exige decidir **quais** informações buscar, não só processar informação dada
- [x] Entrada é não estruturada (texto livre, documento, relato)
- [x] Requer combinar fontes ou ferramentas de formas que variam por caso

O primeiro item fica desmarcado: as contestações caem em poucas categorias conhecidas. Por isso comparamos um workflow de rotas fixas com um agente, e a medição decidiu entre os dois (seção 10). O Marco 3 mostrou que os casos fora dessas categorias são exatamente os que pedem o agente.

## 7. Como saberemos que funcionou

Cinco casos de teste, com a resposta esperada:

1. **T-201, padaria:** duas cobranças com o mesmo NSU. Duplicidade; estorno imediato (KB-004).
2. **T-202, assinatura:** cancelada há 2 dias e ainda cobrada. Prazo de 15 dias úteis do lojista; ainda não cabe chargeback (KB-003).
3. **T-203, hotel:** dois lançamentos de R$ 600,00. Um é diária; o outro, caução não capturada que expira em 5 dias úteis (KB-001).
4. **T-204, relato vago:** "sumiu meu limite e dinheiro". Pix atípico de R$ 2.800,00 às 03:15; bloqueio cautelar e MED (KB-005).
5. **T-205, joalheria:** compra de R$ 1.200,00 não reconhecida. Compra presencial com chip e senha; bloqueio e perícia (KB-002).

## 8. Escopo

| | |
|---|---|
| **Dentro** — o mínimo que precisa funcionar | Ler o chamado, consultar as cinco fontes e redigir resposta com causa, evidência e próximo passo |
| **Fora** — tentação explicitamente descartada | Executar estorno, bloqueio ou MED; dados ou sistemas reais; conversa com várias mensagens |

## 9. Riscos

| Risco | Como perceberemos cedo | Plano B |
|---|---|---|
| A rota fixa não consulta a fonte que decide o caso | Benchmark com caso armadilha (T-203) | Acrescentar a consulta à rota como etapa em Python |
| O agente inventa prazo ou procedimento | Leitura de cada resposta contra a política | Exigir na instrução que cite a política |
| A API rejeita a saída do modelo (erro 400) | O rastro registra `ERRO_API` | Nova tentativa automática, com registro |
| O avaliador por termos marca acerto falso | Leitura manual das respostas | Avaliar causa e encaminhamento separadamente |

## 10. Hipótese e resultado

- **Hipótese inicial:** o workflow basta nos casos rotineiros e custa menos; falha na caução (T-203) e no relato vago (T-204).
- **Marco 1:** o workflow errou só o T-203 e custou metade. Acertou o T-204, contrariando a hipótese. O agente achou todas as causas, mas errou o encaminhamento em 4 casos (`docs/limitacoes.md`).
- **Marco 2:** com a consulta à adquirente, a busca na base e o guardrail, o workflow acertou 21 de 21 em 3 rodadas, e o agente 18 de 21, custando 2,5 vezes mais (`docs/marco2.md`).
- **Marco 3:** em 2 casos fora das rotas (T-208 e T-209), o workflow "acertou sem apurar" nas 3 rodadas: inventou a evidência, e o avaliador aprovou. O agente apurou e acertou os dois.
- **Decisão final:** depende do caso. Workflow para o que cabe nas rotas (21 de 21, 2,85 vezes mais barato); agente para o que não cabe. A regra de escalonamento entre os dois é uma hipótese a validar (`docs/relatorio.md`).
