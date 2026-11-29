# Canvas Analytics

O Canvas Analytics é a forma final do dashboard no DA-R3: uma síntese visual do desempenho do produto e do
projeto ao longo do semestre, da R1 à R3. A versão viva fica na primeira aba do
[dashboard](https://2026-2-unb-fcte-unieuro-med-docs.streamlit.app), **"Canvas Analytics"**, e é recalculada
a cada coleta. Esta página explica como o canvas foi montado e registra os achados de **29/11/2026**.

## Método

O canvas segue o **Software Analytics Canvas**, o artefato que Choma et al. (2019) propõem no artigo *Towards
an artifact to support agile teams in software analytics activities*, leitura obrigatória da aula de qualidade.
Ele foi feito para equipes ágeis planejarem e acompanharem as atividades de *software analytics*, e cada bloco
responde a uma pergunta-guia.

**Tabela 1:** Blocos do Software Analytics Canvas

| Bloco | Nome no artigo | Pergunta-guia |
|---|---|---|
| Questões-chave | *Key Issues* | O que queremos saber sobre o software, o processo e/ou os padrões de uso? |
| Fontes de dados | *Data Sources* | Quais fontes de dados podem fornecer informação sobre as questões levantadas? |
| Coleta de dados | *Data Gathering* | Como coletar e analisar os dados do software relacionados a esta questão? |
| Achados | *Insights* | O que descobrimos com a análise? |
| Limiares de qualidade | *Quality Thresholds* | Que parâmetros podemos estabelecer para avaliar a qualidade das nossas decisões? |
| Implementação do analytics | *Analytics Implementation* | Como implementar as tarefas de analytics junto com as outras tarefas? |
| Metas incrementais | *Incremental Goals* | Que metas incrementais podemos definir a partir dos achados da análise de dados? |

**Fonte:** Choma et al. (2019), Figura 1, com as perguntas-guia traduzidas

Duas melhorias que o próprio artigo registra, na sessão de design participativo (seção V), foram adotadas: o
limiar de qualidade tem duas partes, **mínimo** e **meta**, e a implementação do analytics se divide em **a fazer,
em andamento, feito e impedimentos**.

Na adaptação, cada questão-chave é uma área que o professor pede na análise da R3: escopo, tempo, custo,
qualidade do produto, riscos, pessoas e processo. Cada questão vira um cartão no dashboard, com os blocos
rotulados, e a cor do cartão é a faixa da última medida da série principal da questão. As tarefas do bloco de
implementação do analytics ficam no fim da aba. Os **achados são calculados** com os mesmos dados das outras abas. As questões, as fontes, as
metas, as leituras e as tarefas são **escritas pela equipe** e ficam em `dashboard/src/canvas.py`.

## Questões-chave

**Tabela 2:** Questões-chave, fontes, limiares e metas

| Área | Questão-chave | Fontes de dados | Limiar (mínimo / meta) | Metas incrementais |
|---|---|---|---|---|
| Escopo | Entregamos as histórias que planejamos? | ZenHub | APC 0,60 / 0,80 (Plano de Qualidade, Tabela 3) | D-R2-01, D-R3-01, D-R3-04 |
| Tempo | As releases saíram na data e no ritmo planejado? | ZenHub e tags do GitHub | SPI 0,80 / 0,90 (Plano de Custos, seção 6) | D-R2-02, D-R3-04 |
| Custo | O custo está dentro do orçamento? | Plano de Custos e ZenHub | CPI 0,80 / 0,90 (Plano de Custos, seção 6) | Apurar as horas reais por sprint |
| Qualidade do produto | A qualidade interna do código se mantém? | SonarCloud (APP e IA) | Índice Q 0,60 / 0,80 (Plano de Qualidade, Tabela 3) | D-R2-03, D-R2-04 |
| Segurança e confiabilidade | O produto tem vulnerabilidades ou defeitos prováveis? | SonarCloud (APP e IA) | Nota B / A | D-R3-03, D-R2-04 |
| Testabilidade | Os testes dão confiança de que o produto funciona? | SonarCloud e Plano de Testes Funcionais | Cobertura 80% (Plano de Qualidade) / 85% na R1 e na R2 e 90% na R3 (cronograma) | D-R3-02 |
| Processo e fluxo | O fluxo de trabalho anda sem travar? | GitHub Actions e ZenHub | P1 e P 0,60 / 0,80 (Plano de Qualidade, Tabela 3) | D-R2-02, D-R3-04 |
| Riscos | Os riscos mais graves estão sob controle? | Plano de Gestão de Riscos | Todo risco Elevado com resposta / nenhum risco Elevado | D-R2-01, D-R3-05, revisar os riscos |
| Pessoas | O trabalho está distribuído entre os integrantes? | Autoria no GitHub (não coletada) | Não definido | Coletar a autoria por integrante |

As decisões citadas estão em [Decisões gerenciais da R2](decisoes-gerenciais-r2.md) e
[Decisões gerenciais da R3](decisoes-gerenciais-r3.md).

## Achados de 29/11/2026

Os valores contam só as histórias **aceitas**, como o Agile EVM. Entre parênteses, o valor com as histórias em
Aceitação PO, quando é diferente. `n/m` é não medida, e o asterisco marca um índice parcial, calculado sem o
sucesso dos testes (ST).

**Tabela 3:** Achados por release

| Área | Indicador | R1 | R2 | R3 | Faixa na R3 |
|---|---|---:|---:|---:|---|
| Escopo | APC | 1,00 | 1,00 | 0,05 (0,42) | Crítico |
| Tempo | SPI | 1,00 | 1,00 | 0,06 (0,44) | Crítico |
| Tempo | Tag da release do aplicativo | v1.0.0 em 28/09 | v2.0.0 em 26/10 | v3.0.0 ainda não publicada | — |
| Custo | CPI, com custo real estimado | 1,00 | 1,00 | 0,06 (0,44) | Crítico |
| Qualidade do produto | Índice Q do APP | 0,91\* | 0,96 | 0,95 | Adequado |
| Qualidade do produto | Índice Q da IA | 0,83\* | 0,90\* | 0,96\* | Adequado |
| Segurança e confiabilidade | Segurança do APP / da IA | A / A | A / C | A / A | Adequado |
| Segurança e confiabilidade | Confiabilidade do APP / da IA | A / A | A / C | A / A | Adequado |
| Testabilidade | Cobertura do APP / da IA, na versão de cada release | 96,0% / 0,0% | 98,3% / 95,3% | 97,7% / 95,4% | Adequado |
| Processo e fluxo | Sucesso do *pipeline* (P1) | 0,94 | 0,99 | 0,97 | Adequado |
| Processo e fluxo | Índice de processo (P) | 0,98 | 0,89 | 0,69 | Atenção |
| Processo e fluxo | Pontos planejados por sprint / aceitos | 21 / 21 | 50,5 / 20 | 136,5 / 4 | — |
| Riscos | Riscos de grau Elevado na última revisão | 1 (R01) | 2 (R01, R11) | 3 (R01, R06, R11) | Atenção |
| Pessoas | Contribuição por integrante | n/m | n/m | n/m | Não medida |

**Fonte:** dashboard do projeto, aba "Canvas Analytics", com os dados de 29/11/2026

**Leitura.**

- **Produto.** O produto chega à R3 com a qualidade interna e a segurança na faixa adequada. A IA saiu da nota C
  em segurança e em confiabilidade na R2 e voltou para A, depois da correção priorizada (D-R3-03). A
  cobertura do aplicativo ficou acima da meta nas três releases; na IA, a R1 ficou em 0%, porque a única
  versão medida até ali ainda não tinha testes. O teste de sistema no tablet ainda não foi medido.
- **Projeto.** O projeto entregou todo o escopo planejado na R1 e na R2, mas a R3 está na faixa crítica em
  escopo, tempo e custo. Há duas causas:
    - a equipe planejou bem acima da velocidade (136,5 pontos por sprint, contra 4 aceitos);
    - a maior parte do que foi entregue ainda espera o aceite do PO.
- **Custo.** O custo real não é apurado, então o CPI repete o SPI e não diz se a equipe gastou mais ou menos
  que o previsto.

Os valores da R3 são de 29/11 e mudam até o fechamento da release, em 30/11. A página de
[Decisões gerenciais da R3](decisoes-gerenciais-r3.md) usa os valores de 28/11; o APC da R3 com as histórias
em Aceitação PO passou de 0,34 para 0,42 porque mais histórias chegaram a essa coluna.

## Implementação do analytics

**Tabela 4:** Implementação do analytics em 29/11/2026

| A fazer | Em andamento | Feito | Impedimentos |
|---|---|---|---|
| Retrospectiva crítica do uso de IA ([DOCS #143](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/143)) | Planejado × realizado do semestre ([DOCS #141](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/141)) | Ajuste do dashboard à avaliação da R2 ([DOCS #116](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/116)) | *Throughput* e *lead time*: a coleta não traz as datas de movimentação entre as colunas do ZenHub |
| Testes funcionais no tablet ([APP #144](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/144)) | Canvas Analytics ([DOCS #140](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/140)) | Plano de testes funcionais ([DOCS #133](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/133)) | As horas reais da equipe não são apuradas |
| | Relatório de Encerramento ([DOCS #138](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/138)) | Decisões gerenciais da R3 ([DOCS #142](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/142)) | O SonarCloud não separa os testes por nível |
| | | | A autoria por integrante não é coletada |

## Limitações

- **Parte escrita à mão.** As questões, as leituras, as metas e as tarefas são texto da equipe, revisado em
  29/11. Os achados são recalculados a cada coleta; o texto, não.
- **Pessoas não medida.** A autoria de commits, PRs e revisões por integrante não é coletada.
- **Sem medidas de fluxo.** *Throughput* e *lead time* dependem das datas de movimentação entre as colunas do
  ZenHub.
- **Custo real estimado.** O AC é estimado pelo PPC × BAC, e por isso o CPI é igual ao SPI.

## Referência

CHOMA, J.; GUERRA, E. M.; DA SILVA, T. S.; ZAINA, L. A. M.; CORREIA, F. F. Towards an artifact to support agile
teams in software analytics activities. In: International Conference on Software Engineering and Knowledge
Engineering (SEKE), 31., 2019, Lisboa. *Proceedings* [...]. Pittsburgh: Knowledge Systems Institute, 2019. p. 88-93.
DOI: [10.18293/SEKE2019-146](https://doi.org/10.18293/SEKE2019-146).

## Histórico de versão

| Versão | Data | Descrição | Autor | Revisor |
|:------:|------|-----------|-------|---------|
| `1.0` | 29/11/2026 | Canvas Analytics do DA-R3 | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | |
