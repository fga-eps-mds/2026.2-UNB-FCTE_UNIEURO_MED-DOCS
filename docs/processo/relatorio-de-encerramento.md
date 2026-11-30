# Relatório de Encerramento

**Projeto MED · EPS 2026.2 · UnB/FCTE e UNIEURO**

## Produto e entregas por release

O MED é um aplicativo Android para apoiar o rastreio cognitivo de pessoas idosas. O profissional conduz no tablet uma avaliação com três tarefas de desenho, e o aplicativo armazena localmente os registros do atendimento e os desenhos. O MVP foi planejado para funcionar offline e apresentar os resultados ao profissional. O paciente recebe uma tela de encerramento sem escore. [Visão do Produto](../produto/visao.md)

| Release | Incremento com evidência disponível | Histórias aceitas até a data-alvo ou o corte | Histórias aceitas × planejadas na coleta de 29/11 | Pontos aceitos × planejados na coleta de 29/11 |
|---|---|---:|---:|---:|
| R1 · 28/09 | Telas navegáveis de cadastro e login, com validações básicas no cadastro. A persistência e a autenticação entraram no incremento seguinte. [APP v1.0.0](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/tree/v1.0.0) | 0 | 2 de 2 | 21 de 21 |
| R2 · 26/10 | Cadastro e login locais, área inicial do profissional, registro de atendimento, TCLE e fluxo de desenho com relógio, cubo e trilha. [APP v2.0.0](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/tree/v2.0.0) | 0 | 6 de 6 | 40 de 40 |
| R3 · 30/11 | Inferência local demonstrada no tablet com dados de teste. Até 29/11, a branch de integração recebeu a exibição do escore e de informações sobre o resultado e a inclusão do resultado do modelo na exportação XML. [Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md), [APP PR 160](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/160) e [APP PR 165](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/165) | 1 até 29/11 | 1 de 17 | 8 de 146 |

A contagem usa as histórias estimadas no ZenHub e atribui cada uma à release da primeira sprint em que foi estimada. O aceite registrado em novembro entra na release de origem, mesmo quando posterior ao marco. Por isso, o total retrospectivo da R1 e da R2 difere do total na data-alvo. A R3 inclui as sprints 4 e 5 nesse cálculo. A sprint 6 termina em 06/12, no período da release final. [Coleta do ZenHub](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/blob/0d1712daa6166b12113930fbfa2539efa4f3cc0e/analytics-raw-data/zenhub_analytics.json) · [Medidas do dashboard](../metricas/medidas-do-dashboard.md)

## Planejado × realizado

O recorte encerra em 29/11/2026 e usa o modo **somente histórias aceitas**. Para qualidade, a tabela identifica as versões medidas disponíveis até essa data. [Dashboard gerencial](https://2026-2-unb-fcte-unieuro-med-docs.streamlit.app)

| Dimensão | Planejado | Realizado no recorte |
|---|---|---|
| Custo | O custo previsto do projeto é de R$ 94.236,09, incluindo a release final. A soma dos BAC da R1 à R3 é de R$ 91.087,16. Com a reserva gerencial, o orçamento total autorizado é de R$ 98.947,89. | Valor planejado acumulado de R$ 90.637,31 e valor agregado de R$ 76.205,22. O custo real está sem apuração. O dashboard estima o AC em R$ 90.637,31, igual ao valor planejado no recorte. [Plano de Custos](plano_de_custos.md) |
| Tempo | Marcos em 28/09, 26/10 e 30/11. | Tags da R1 e R2 em 28/09 e 26/10. Os aceites dessas releases foram registrados depois dos marcos. O recorte termina um dia antes do marco da R3. [Cronograma](cronograma.md) · [Versões do APP](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/tags) |
| Escopo | 25 histórias e 207 pontos planejados no recorte. | 9 histórias e 69 pontos aceitos. Na R3, 7 histórias somavam 54 pontos em Aceitação PO na coleta de 29/11, além da história já aceita. [Coleta do ZenHub](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/blob/0d1712daa6166b12113930fbfa2539efa4f3cc0e/analytics-raw-data/zenhub_analytics.json) |
| Qualidade | Cobertura mínima de 85% na R1 e R2 e de 90% na R3, com evidências de teste previstas no cronograma. | Cobertura medida do APP de 96,0% na R1 (v1.0.0), 98,3% na R2 (v2.0.0) e 97,7% na R3 (v2.1.27). O índice Q-Rapids do APP foi 0,91 (parcial), 0,96 e 0,95, respectivamente. A cobertura global não distingue os níveis de teste. [Plano de Qualidade](plano_de_qualidade.md) |

A R3 concentra a diferença entre o valor agregado e o planejado. O compromisso das sprints 4 e 5 ficou acima da capacidade observada, e parte das histórias seguia em Aceitação PO no corte. Na qualidade, a cobertura do APP caiu em relação à R2 e se manteve acima da meta. Os desvios das quatro dimensões, suas causas e evidências estão em [Planejado × realizado do semestre](../metricas/planejado-x-realizado.md).

## Decisões gerenciais do semestre

Os registros da equipe estão nas páginas de [Decisões gerenciais da R2](../metricas/decisoes-gerenciais-r2.md) e de [Decisões gerenciais da R3](../metricas/decisoes-gerenciais-r3.md). Na R2, a equipe reuniu as histórias em um formulário único e acompanhou o retorno do PO, o que permitiu registrar os aceites. Na R3, o escopo foi revisto com o PO e a exclusão de pacientes e exames deu lugar à marcação como teste ou material de ensino. A equipe também passou a incorporar ao APK um modelo de IA de uma release identificada.

## Como usamos IA neste semestre

Usamos IA generativa como ferramenta auxiliar. No desenvolvimento, trabalhamos com uma abordagem de SDD (*Spec-Driven Development*), usando a especificação da tarefa para orientar o trabalho com a IA. Também usamos a ferramenta para apoiar a escrita de código e de documentos auxiliares, incluindo o Código de Conduta, identificar possíveis erros e levantar alternativas em assuntos que a equipe ainda estava aprendendo. Revisamos o material antes de submeter cada tarefa. [Código de Conduta](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/blob/main/CODE_OF_CONDUCT.md)

| O que a IA produziu | Como a equipe tratou a saída |
|---|---|
| Implementação de fórmulas do Q-Rapids e da agregação dos indicadores de qualidade. | Aceitamos após testes automatizados e recálculo independente de uma versão. |
| Contagem de zero defeitos quando a coleta de bugs ainda estava indisponível. | Descartamos o zero e registramos o indicador como **não medido**. |
| Sugestão de interpretar a estimativa de custo ao término (EAC) da R3 como previsão de gasto. | Descartamos essa interpretação. O custo real ainda não era apurado, e o índice de custo repetia o de prazo por construção do cálculo. |

O julgamento humano foi necessário para conferir as sugestões com as especificações, as fontes e o contexto do projeto. Também coube à equipe decidir quais alternativas incorporar e validar a interpretação dos indicadores. Os exemplos vêm dos registros de uso crítico da [R2](../metricas/decisoes-gerenciais-r2.md#uso-critico-de-ia-na-analise) e da [R3](../metricas/decisoes-gerenciais-r3.md#uso-critico-de-ia-na-analise). A coletânea de prompts e saídas está prevista na [retrospectiva do DA-R3](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/143).

## Lições aprendidas

- Usar a capacidade observada e limitar o trabalho em andamento. O planejamento das sprints 4 e 5 ficou acima da velocidade da equipe, e a Sprint 6 priorizou concluir o que já estava em revisão. [Decisões gerenciais da R3](../metricas/decisoes-gerenciais-r3.md#d-r3-04-na-sprint-6-terminar-o-que-esta-em-revisao-antes-de-comecar-historia-nova)
- Registrar separadamente a entrega técnica e o aceite formal. As tags da R1 e da R2 saíram nas datas previstas, e os aceites foram registrados nas semanas seguintes. [Planejado × realizado do semestre](../metricas/planejado-x-realizado.md#tempo)
- Complementar a cobertura automatizada com evidências de execução no APK instalado. Os cenários no tablet verificam comportamentos do produto entregue, como instalação, funcionamento offline e inferência. [Plano de Qualidade](plano_de_qualidade.md)

## Limitações do produto

- O escopo é de rastreio cognitivo. Diagnóstico, prescrição e integração com prontuário eletrônico estão fora do escopo. [Visão do Produto](../produto/visao.md)
- O desempenho do modelo é documentado em experimentos com um conjunto específico de desenhos. A reprodução do modelo de referência obteve AUC média de 0,765, frente a 0,838 no artigo reproduzido. [Experimentos e resultados](../produto/modelo-ia-experimentos.md#resultado-principal)
- A homologação do APK no tablet e os aceites restantes dependem das evidências de teste e do retorno do parceiro. [Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)

## Próximos passos para o parceiro

- Enviar o APK da R3 e o formulário de aceite para homologação no tablet. Registrar o retorno do parceiro e priorizar os ajustes para a release final. [Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)
- Consolidar a entrega do APK, da documentação, dos resultados e das limitações do incremento validado, conforme o encerramento previsto no [Roadmap do Produto](roadmap.md).

## Histórico de versões

| Versão | Data | Descrição | Revisão |
|---|---|---|---|
| 0.1 | 29/11/2026 | Primeira versão para a R3, com dados parciais | [Revisões do PR #145](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/pull/145) |
| 0.2 | 29/11/2026 | Alinhamento com o Plano de Custos e o recorte de 29/11, consolidação da análise e das lições aprendidas | — |
