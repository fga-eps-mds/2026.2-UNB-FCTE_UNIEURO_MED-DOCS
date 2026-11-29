# Decisões gerenciais da R3

Esta página registra as decisões gerenciais do DA-R3. O cronograma da disciplina pede **pelo menos cinco decisões**,
cada uma com **causa, análise, decisão e resultado**. A página retoma as quatro decisões da
[R2](decisoes-gerenciais-r2.md) com o resultado observado e registra cinco decisões novas, tomadas entre a Sprint 4 e a
Sprint 6.

Os valores são do dia **28/11/2026**, calculados pelo código do dashboard com os dados de `analytics-raw-data/`
coletados nesse dia. A qualidade do aplicativo é a da versão **2.1.25**, a última analisada pelo SonarCloud nesses
dados. Os indicadores estão explicados em [Medidas do dashboard](medidas-do-dashboard.md),
[Qualidade do produto](qualidade-do-produto.md) e [Processo e comparação R1 × R2](processo-e-comparativo.md).

## Os números da R3

**Tabela 1:** Indicadores por release, no modo "somente histórias aceitas"

| Indicador | R1 | R2 | R3 (até 28/11) |
|---|---:|---:|---:|
| Pontos planejados (PRP) | 21 | 40 | 146 |
| Pontos aceitos (RPC) | 21 | 40 | 8 |
| Pontos em Aceitação PO | 0 | 0 | 41 |
| Pontos planejados por sprint | 21 | 50,5 | 136,5 |
| Velocidade (pontos aceitos por sprint) | 21 | 20 | 4 |
| APC (RPC ÷ PRP) | 1,00 | 1,00 | 0,05 (0,34 com Aceitação PO) |
| SPI e CPI | 1,00 | 1,00 | 0,06 (0,36 com Aceitação PO) |
| Sucesso do *pipeline* (P1) | 0,94 | 0,99 | 0,97 |
| Índice de processo (P) | 0,98 | 0,89 | 0,69 (0,78 com Aceitação PO) |
| Qualidade do produto do aplicativo (Q) | 0,91\* | 0,96 | 0,95 |
| Qualidade do produto da IA (Q) | 0,83\* | 0,90\* | 0,96\* |

\* Índice parcial: calculado sem o sucesso dos testes (ST), que não foi medido nessa versão.

**Fonte:** dashboard do projeto, abas "Agile EVM e Velocity" e "Q-Rapids e R1 × R2", com os dados de 28/11/2026

A R2 aparece agora com APC 1,00 e P 0,89, e não com os valores da [página da R2](decisoes-gerenciais-r2.md) (APC 0 e
P 0,58). O aceite de 11/11 entrou na sprint em que cada história foi cotada, pela regra que o dashboard passou a usar em
16/11 ([DOCS #116](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/116)).

**Tabela 2:** Decisões gerenciais da R3

| Id | Decisão | Indicador de origem | Situação em 28/11 |
|---|---|---|---|
| D-R3-01 | Fechar o escopo da R3 com o PO e trocar a exclusão pela marcação | Pontos planejados × velocidade | Cumprida |
| D-R3-02 | Testar o APK instalado antes de entregar a R3, em vez de julgar a qualidade só pela cobertura | Testabilidade medida só pela cobertura | Plano publicado; execução pendente |
| D-R3-03 | Priorizar a qualidade e o versionamento da IA antes de entregar o modelo no APK | Segurança e confiabilidade da IA | Cumprida |
| D-R3-04 | Na Sprint 6, terminar o que está em revisão antes de começar história nova | Pontos planejados por sprint e estabilidade do PRP | Em andamento |
| D-R3-05 | Responder ao risco do modelo (R11) mantendo o conjunto de dados e corrigindo o preparo da imagem | Matriz de riscos (R11 e R12) | Cumprida; R11 a reavaliar |

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026

## Resultado das decisões da R2

**Tabela 3:** O que aconteceu com as decisões da R2

| Decisão | O que foi feito | Resultado em 28/11 |
|---|---|---|
| D-R2-01: levar o aceite pendente para a reunião da R2 e registrar o risco | O aceite não foi feito ao vivo na reunião de 30/10. Lucas preparou um formulário único com todas as histórias pendentes, e o professor pediu ao PO e ao cliente que o respondessem no feriado de 02/11 ([Ata 11](../atas-reunioes/Ata-11-EPS-2026-10-30-PO.md)). Sem resposta até 09/11, a equipe decidiu seguir o desenvolvimento sem esperar o aceite, validou as histórias da R3 na própria reunião e passou a lembrar o PO pelo WhatsApp ([Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md)). O R06 foi registrado como risco concretizado no [plano de riscos](../processo/riscos.md#riscos-concretizados), com essa contingência. | O PO respondeu em 11/11 e aceitou 53 pontos: #5, #6, #7, #9, #11, #21 e #23 ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)). O APC da R2 foi de 0 para 1,00, e o índice de processo da R2, de 0,58 para 0,89. |
| D-R2-02: planejar a Sprint 4 pela capacidade real, sem puxar história nova no meio da sprint | Nenhuma história entrou com a sprint em andamento na Sprint 4 nem na Sprint 6. Na Sprint 5, saíram 16 pontos. | **Parcial.** A regra de não puxar história nova foi cumprida. A de planejar pela capacidade, não: o compromisso foi de 82 pontos na Sprint 4, 207 na Sprint 5 e 138 na Sprint 6, contra 8, 0 e 0 pontos aceitos (a Sprint 6 ainda está em andamento). Isso levou à D-R3-04. |
| D-R2-03: manter e estender o padrão de comentar as regras de negócio | O padrão seguiu nos arquivos novos. | A densidade de arquivos comentados (m2) foi de 0,39 na R2 para 0,43 na R3, e a qualidade do código (QC), de 0,78 para 0,80, ainda no limite da faixa de atenção. 89 dos 156 arquivos de código continuam fora da faixa. |
| D-R2-04: corrigir os problemas abertos no SonarCloud | Os três problemas foram corrigidos antes da versão 2.0.0, e m7 e m8 chegaram a 1,00 na R2. | Na R3 surgiram problemas novos: m7 caiu para 0,99 (`home-screen.tsx` e `patient-detail-screen.tsx`) e m8 para 0,97 (`attendance-repository.ts`, `database.ts`, `xml-exportacao.ts` e `resultado.ts`). Próximo passo: corrigir ou registrar a exceção antes da v3.0.0. |

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026

## D-R3-01: Fechar o escopo da R3 com o PO e trocar a exclusão pela marcação

**Causa.** Em 16/11, faltavam duas semanas para a R3, e a Sprint 5 tinha começado com **207 pontos**, mais de dez vezes
a velocidade da R2 (20 pontos aceitos por sprint). No ritmo medido, a equipe precisaria de mais de dez sprints para
entregar o que estava planejado, e restavam duas. Em 09/11, o cliente tinha definido que um exame finalizado não pode
ser apagado de jeito nenhum ([Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md)), mas as histórias
[#47](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/47) e
[#58](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/58) ainda pediam a exclusão.

**Análise.** Com o quadro da Sprint 5 no ZenHub, a equipe separou cada história em três grupos: o que entrega, o que
implementa até 30/11 e o que propõe deixar de fora. A exclusão contrariava a regra do cliente e a preservação dos
dados da pesquisa.

**Decisão.** Na reunião de 16/11 ([Ata 13](../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md)):

- o escopo da R3 ficou fechado, história por história;
- no lugar da exclusão, o médico marca o paciente ou o exame como teste ou material de ensino;
- a remoção de contas saiu da R3.

A equipe propôs tirar a explicação do que influenciou o resultado da [#14](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/14).
O PO contestou, e ela ficou.

**Resultado.**

- A marcação foi entregue nas duas histórias: na #58 pelo PR [#147](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/147)
  e na #47 pelo PR [#156](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/156). As duas estão em
  Aceitação PO.
- O código da exclusão foi removido pelo PR [#161](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/161).
- A exportação de todos os exames pelo responsável pela pesquisa, que estava como "talvez", entrou pelo PR
  [#149](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/149).
- O mapa do que influenciou o resultado da #14 está em revisão nos PRs
  [#160](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/160) e
  [#162](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/162).
- A Sprint 5 fechou com 191 pontos, 16 a menos que no início.

**Responsável.** Gabriel conduziu a revisão do escopo na reunião de 16/11.

## D-R3-02: Testar o APK instalado antes de entregar a R3, em vez de julgar a qualidade só pela cobertura

**Causa.** O professor cobrou na aula de 09/11 que os testes funcionais já deveriam ter sido feitos
([DOCS #133](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/133)). Os critérios da R3 pedem
testes de unidade, integração, sistema e GUI, além de testes de aceitação executados e documentados. Na aba
"Qualidade de Produto" do dashboard, a testabilidade do aplicativo está na faixa adequada, mas só pela cobertura
(98,3%): o SonarCloud não separa os testes por nível. Das evidências que o
[Plano de Qualidade](../processo/plano_de_qualidade.md) prevê para o teste de sistema, nenhuma foi medida: E3
(retomada sem perda de dados), E6 (escore fora das telas do paciente), E7 (tempo de inferência), E8 (memória e
tamanho do APK) e E9 (instalação do APK). Só a E5, as permissões de rede do APK, é conferida automaticamente, no
*pipeline* de release.

**Análise.** A cobertura alta mostra que o código é exercitado pelos testes automatizados, mas nenhum deles roda no
APK instalado no tablet. Julgar a entrega só pela cobertura daria um falso sinal de qualidade: a equipe não teria como
afirmar que o produto entregue funciona do jeito que o médico vai usar.

**Decisão.** Mudar o critério de qualidade da entrega: além da cobertura e do *quality gate*, o APK da R3 deve passar
pelos cenários de teste no tablet antes de ir para o PO e para o cliente. Para isso, a equipe reservou esforço e responsáveis
na reta final:

1. publicar o [Plano de Testes Funcionais](../processo/testes-funcionais.md)
   ([DOCS #133](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/133)), com os cenários tirados
   dos critérios de aceitação.
2. abrir as tarefas de execução: os testes no tablet ([APP #144](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/144)),
   os de ponta a ponta no APK ([APP #145](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/145))
   e o roteiro em modo avião ([APP #15](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/15)).

**Resultado.** O plano foi publicado em 21/11. Em 28/11, a execução ainda não foi feita: a #144 está em Sprint
Backlog e a #145, em andamento. O resultado será medido até 30/11, com o APK da R3.

**Responsável.** Plano: Gabriel. Execução: Cláudio (#144 e #145) e Thales (#15).

## D-R3-03: Priorizar a qualidade e o versionamento da IA antes de entregar o modelo no APK

**Causa.** Na aba "Qualidade de Produto" do dashboard, o repositório de IA ficou na R2 com segurança C (2
vulnerabilidades) e confiabilidade C (1 bug), as duas na faixa crítica. Na avaliação da R2, o professor apontou que o *pipeline* da IA tinha quebrado na última execução e
que **o treinamento do modelo não estava versionado** ([Ata 11](../atas-reunioes/Ata-11-EPS-2026-10-30-PO.md)).

**Análise.** O modelo de IA vai para o tablet na R3. Sem a versão do treino, a equipe não consegue dizer qual modelo
está no APK, nem com quais dados e parâmetros ele foi treinado. O professor também apontou que a parte de IA do
escopo estava subvalorizada. Levar ao tablet um modelo sem versão, vindo de um repositório com segurança C, poria
em risco justamente a parte do produto que calcula o escore.

**Decisão.** Dar prioridade, no repositório de IA, à correção da qualidade e ao versionamento, para que o modelo do APK
de entrega venha de um treino registrado e de um repositório sem problemas críticos:

- corrigir os apontamentos do SonarCloud ([IA #18](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/issues/18),
  PR [IA #19](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/pull/19), 05/11) e o *pipeline* com as vulnerabilidades ([IA #28](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/issues/28),
  fechada em 19/11).
- registrar os treinos no MLflow (PR [IA #27](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/pull/27),
  06/11).
- rodar os testes do treino no *pipeline* (PR [IA #31](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/pull/31),
  18/11).
- pôr no APK o modelo publicado na release da IA (PR [APP #159](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/159),
  28/11).

**Resultado.**

- Na R3, a segurança e a confiabilidade da IA passaram de C para A, e o índice de qualidade da IA, de 0,90 para 0,96.
- O modelo do APK agora vem de uma release identificada.
- Ainda falta medir o sucesso dos testes da IA (ST), que aparece como não medido.

**Responsável.** Artur (PRs IA #19 e #27 e APP #159) e Vitor (PR IA #31).

## D-R3-04: Na Sprint 6, terminar o que está em revisão antes de começar história nova

**Causa.** A Sprint 5 fechou com 0 pontos aceitos e 28 em Aceitação PO. Na R3, a equipe planejou em média 136,5
pontos por sprint, contra 4 pontos aceitos por sprint. No fim da Sprint 5, várias histórias estavam abertas ao mesmo
tempo, entre Em andamento e Review/QA ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)).

**Análise.** Com muitas histórias começadas ao mesmo tempo, nenhuma chega ao fim e ao aceite. A D-R2-02 tinha pedido
o planejamento pela capacidade, e isso não aconteceu nas sprints 4 e 5.

**Decisão.** O plano da Sprint 6, apresentado em 23/11 ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)), é
terminar o que já está em revisão e o modelo no aplicativo, sem puxar história nova para a sprint. O que está em revisão: a área do
superusuário, a exportação de todos os exames, o alto contraste nas configurações, a tela de recuperação de senha e a
marcação do exame.

**Resultado, até 28/11.**

- Nenhum ponto entrou com a sprint em andamento.
- A `develop` do aplicativo recebeu 15 PRs mesclados de 23/11 a 28/11. Entre eles estão os cinco itens que estavam em
  revisão e o modelo:
  - a área do superusuário (PR #131);
  - os ajustes do teste nas configurações, com o alto contraste da
    [#24](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/24) (PR #143);
  - a tela de recuperação de senha da [#48](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/48) (PR #148);
  - a exportação de todos os exames (PR #149);
  - a marcação do exame e do paciente (PRs #147 e #156);
  - o escore calculado no tablet da [#12](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/12) (PR #157).

O efeito no aceite só aparece depois da resposta ao formulário de aceite, que vai com o APK da R3 em 30/11.

**Responsável.** Gabriel apresentou o plano em 23/11; a execução é de toda a equipe.

## D-R3-05: Responder ao risco do modelo (R11) mantendo o conjunto de dados e corrigindo o preparo da imagem

**Causa.** Na matriz de riscos do dashboard, o R11 (resultados insatisfatórios da solução) subiu de 16 para 20, grau
Elevado, na revisão de 08/11. O R12 (falta de dados adequados), apontado como a causa, subiu de 6 para 9
([Plano de Gestão de Riscos](../processo/riscos.md)). Na reunião de 09/11
([Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md)):

- Thales contou que o modelo errava com frequência nos testes feitos no celular e no tablet;
- o PO disse que uma das métricas do modelo estava entre 60% e 70%, abaixo dos 80% esperados na área médica;
- o PO avaliou trocar o conjunto de dados, o que poderia reduzir o teste ao desenho do relógio.

**Análise.** Havia duas respostas possíveis ao risco, a duas semanas da R3:

- **Trocar o conjunto de dados.** Exigiria refazer o preparo do desenho, que depende do formato do treino, e treinar o
  modelo de novo. O conjunto alternativo que o PO encontrou (NHATS) só tem o relógio, e ele ainda não tinha tido tempo
  de estudá-lo ([Ata 13](../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md)).
- **Manter o conjunto e o modelo da R2 e atacar a causa no aplicativo.** O estudo do preparo da imagem
  ([IA #21](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/issues/21), Tabela 9 do PR
  [IA #29](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-IA/pull/29)) mostrou que o mesmo modelo muda de
  resultado conforme o desenho é preparado:
    - com o quadro inteiro esticado, a acurácia ficava entre 0,29 e 0,54, conforme o tamanho do desenho;
    - com o recorte central do quadro, entre 0,32 e 0,69;
    - com o traçado redesenhado na caixa do desenho, chegava a 0,77, com 89% a 90% dos pacientes na mesma classe da
      imagem original do conjunto.

**Decisão.** Na reunião de 16/11 ([Ata 13](../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md)), o PO decidiu que o
conjunto não muda: para ele, é melhor ter o produto funcionando agora, e ele mesmo vai readequar o modelo depois do
semestre. A equipe:

- manteve o modelo da R2 e o contrato com o aplicativo (os três desenhos de entrada, uma probabilidade de saída);
- trocou o preparo do aplicativo pelo recomendado no estudo, como o PO descreveu na mesma reunião: a entrada do modelo
  sai dos pontos do traçado, levados para a caixa do desenho (PR
  [APP #135](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/135), 19/11).

**Resultado.**

- Em 23/11 ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)), o modelo rodou dentro do aplicativo no tablet, em
  menos de 2 segundos, com a probabilidade de CCL, o peso de cada desenho e o mapa do que mais pesou.
- Essa demonstração foi feita antes de o modelo entrar na `develop`. Lá, o cálculo do escore entrou pelo PR
  [APP #157](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/157), em 28/11. A tela que mostra o
  escore, o peso de cada desenho e o mapa ainda está no PR
  [APP #160](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/160), aberto em 28/11. Até ele ser
  mesclado, o APK da R3 calcula o escore, mas a tela do resultado informa que o resultado do modelo ainda não está
  disponível.
- O PO considerou adequado o que viu, inclusive o mapa do que influenciou o resultado ("me pareceu tudo adequado").
- O professor disse que a mudança no preparo indica que o aplicativo vai conseguir ajudar o cliente.
- A melhora veio do preparo, com o mesmo modelo da R2 (acurácia de 0,75).

O risco não desapareceu: cerca de 10% dos pacientes ainda mudam de classe só porque o traço é redesenhado (Tabela 9),
e o conjunto continua limitado (R12). A última revisão do plano de riscos é de 08/11, e o R11 precisa ser reavaliado
com esse resultado.

**Responsável.** Artur, no preparo do aplicativo; Thales, no estudo do preparo.

## Uso crítico de IA na análise

Os indicadores desta página foram calculados com apoio de IA generativa (Claude), rodando o próprio código do
dashboard. Cada número foi conferido antes de entrar na página.

**Tabela 4:** Saídas da IA aceitas e rejeitadas

| Saída da IA | Decisão | Como foi conferida |
|---|---|---|
| Cálculo do EVM, de P1 a P3, do Q-Rapids e das características com o código do dashboard | Aceita | Os 41 pontos em Aceitação PO conferem com o quadro do ZenHub (#10, #16, #17, #58 e #59) |
| Incluir como decisão gerencial a criação do primeiro superusuário com o banco | Rejeitada | É uma decisão de produto do PO e não parte de um indicador do dashboard |
| Deixar de fora a troca do preparo da imagem, por ser uma decisão técnica do modelo | Rejeitada na revisão | Escrita como resposta ao R11, que está na matriz de riscos do dashboard, ela é uma decisão de gestão de riscos (D-R3-05) |
| Escrever as decisões dos testes e da IA como tarefas ("fazer o plano", "corrigir a análise") | Rejeitada na revisão | Foram reescritas como decisões de critério de qualidade e de prioridade (D-R3-02 e D-R3-03) |
| Registrar como decisão nova da R3 o "seguir sem esperar o aceite" (Ata 12) | Rejeitada | Na revisão, a equipe viu que repetia o mesmo fato da D-R2-01, o aceite de 11/11; ela foi para o resultado da D-R2-01 |
| Afirmação de que as evidências E3 e E5 a E9 do plano de qualidade nunca foram medidas | Corrigida | O `release.yml` do aplicativo confere as permissões do APK (E5) a cada release; só as evidências de teste de sistema ficaram sem medição |
| Contagem de 16 PRs mesclados no aplicativo desde 23/11 | Corrigida | Um deles (#158) foi mesclado numa branch de história, e não na `develop`; ficam 15 |
| Ler o EAC da R3 que o dashboard mostra (R$ 262.877,30) como previsão de custo | Rejeitada | O AC é estimado e o CPI repete o SPI; o EAC só mostra o tamanho do atraso no aceite |

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026

## Limitações

- **A R3 ainda não terminou.** Os valores são de 28/11, e a R3 fecha em 30/11. O APC, o SPI e o índice de processo
  da R3 mudam com o aceite das histórias.
- **A qualidade do aplicativo é a da versão 2.1.25.** O Q-Rapids usa essa versão, e os PRs mesclados depois dela só
  entram na próxima análise. As características da aba "Qualidade de Produto", como a cobertura de 98,3%, usam a
  medição mais recente do SonarCloud.
- **A R2 é medida pela versão 2.0.0.** É a versão da tag da R2. A [página da R2](decisoes-gerenciais-r2.md) usou a
  1.2.6, de 24/10, e por isso traz m2 de 0,41 e QC de 0,80, e não os 0,39 e 0,78 da Tabela 3.
- **A testabilidade vem só da cobertura.** O SonarCloud não separa os testes por nível, como registra a D-R3-02.
- **Ainda não há medidas de fluxo.** O *throughput* e o *lead time*, pedidos na avaliação da R2, dependem das datas de
  movimentação das issues entre as colunas do ZenHub, que a coleta ainda não traz.
- **O custo real não é apurado.** O AC é estimado, e por isso o CPI é igual ao SPI.

## Histórico de versão

| Versão | Data | Descrição | Autor | Revisor |
|:------:|------|-----------|-------|---------|
| `1.0` | 28/11/2026 | Decisões gerenciais da R3 e resultado das decisões da R2 | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | |
