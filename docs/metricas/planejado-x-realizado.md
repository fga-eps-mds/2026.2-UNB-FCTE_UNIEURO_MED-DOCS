# Planejado × realizado do semestre

Esta página compara o planejado e o realizado do semestre, da R1 à R3, em custo, tempo, escopo
e qualidade, como pede o DA-R3. Os valores são dos dados coletados em **29/11/2026**. O dashboard
mostra a mesma comparação, com a última coleta, na aba **Planejado × Realizado**.

Salvo indicação, os pontos entregues são só os das histórias **aceitas** (fechadas depois do aceite
do PO). A origem e a fórmula de cada medida estão em
[Medidas do dashboard](medidas-do-dashboard.md#planejado-x-realizado-do-semestre).

As causas dos desvios foram redigidas com apoio de IA generativa (Claude), a partir das atas, do
roadmap, dos planos e das decisões gerenciais, e aceitas pela equipe.

## Custo

**Tabela 1:** EVM por release e acumulado do semestre

| Release | BAC | PV (planejado) | EV (realizado) | AC (estimado) | SPI e CPI |
|---|---:|---:|---:|---:|---:|
| R1 | R$ 62.746,77 | R$ 62.746,77 | R$ 62.746,77 | R$ 62.746,77 | 1,00 |
| R2 | R$ 12.595,73 | R$ 12.595,73 | R$ 12.595,73 | R$ 12.595,73 | 1,00 |
| R3 | R$ 15.744,66 | R$ 15.294,81 | R$ 862,72 | R$ 15.294,81 | 0,06 |
| **Semestre** | **R$ 91.087,16** | **R$ 90.637,31** | **R$ 76.205,22** | **R$ 90.637,31** | **0,84** |

**Fonte:** dashboard do projeto, aba "Planejado × Realizado", com os dados de 29/11/2026

Contando também as histórias em Aceitação PO, o EV do semestre vai a R$ 82.028,59 e o SPI a 0,91.
A release final (R$ 3.148,93) fica fora do total.

**Interpretação.** Pela faixa do [Plano de Custos](../processo/plano_de_custos.md), o SPI de 0,84
está em **atenção**. Esse número precisa ser lido junto com o escopo: a R1 concentra 69% do
orçamento do semestre, porque inclui a compra dos computadores, mas só 21 dos 207 pontos
planejados. Como ela aparece 100% entregue, o índice em reais fica muito melhor que o índice em
pontos, em que o semestre entregou 33% (69 de 207).

| Desvio | Causa |
|---|---|
| Contando só as histórias aceitas, o EV ficou abaixo do PV, e a diferença está na R3 | O EV só conta o ponto de história entregue e, nesse modo, a história só conta como entregue com o aceite formal do PO. A R3 concentra as histórias sem esse aceite ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)) |
| O custo real não foi medido, e o CPI repete o SPI | O projeto não tem custo real apurado, e o painel estima o AC pela linha de base de custo ([Plano de Custos](../processo/plano_de_custos.md), seção 6) |
| A linha de base mudou de cerca de R$ 58 mil para R$ 94.236,09 | O plano passou a incluir a compra dos computadores ([Ata 11](../atas-reunioes/Ata-11-EPS-2026-10-30-PO.md)) e foi calculado com 10 integrantes a partir da R2, depois da saída de um integrante ([Plano de Riscos](../processo/riscos.md), R02) |

## Tempo

**Tabela 2:** Datas planejadas e realizadas das releases

| Release | Planejada | Publicada | Publicação | Aceite completo |
|---|---|---|---|---|
| R1 (v1.0.0) | 28/09 | 28/09 | No prazo | 10/11, 43 dias depois |
| R2 (v2.0.0) | 26/10 | 26/10 | No prazo | 16/11, 21 dias depois |
| R3 (v3.0.0) | 30/11 | — | Sem tag publicada | 1 de 17 histórias aceitas |

**Fonte:** tags do MED-APP no GitHub e issues do ZenHub, com os dados de 29/11/2026

**Tabela 3:** Sprints e aceite das histórias estimadas em cada uma

| Sprint | Release | Período planejado | Histórias aceitas | Aceite completo | Situação |
|---|---|---|---:|---|---|
| Sprint 1 | R1 | 14/09 a 27/09 | 2 de 2 | 10/11 | 44 dias depois do fim |
| Sprint 2 | R2 | 28/09 a 11/10 | 3 de 3 | 16/11 | 36 dias depois do fim |
| Sprint 3 | R2 | 12/10 a 25/10 | 3 de 3 | 15/11 | 21 dias depois do fim |
| Sprint 4 | R3 | 26/10 a 08/11 | 1 de 2 | — | Sem aceite há 21 dias |
| Sprint 5 | R3 | 09/11 a 22/11 | 0 de 15 | — | Sem aceite há 7 dias |
| Sprint 6 | Release final | 23/11 a 06/12 | — | — | Sem história nova |

**Fonte:** ZenHub, com os dados de 29/11/2026

Os nomes das sprints são os do ZenHub, que não coincidem com a numeração do
[roadmap](../processo/roadmap.md). A Sprint 6 termina depois de 30/11 e só tem histórias que vieram
das anteriores.

**Interpretação.** As duas releases fechadas saíram no dia planejado. O atraso está no aceite: a
última história da R1 só foi aceita 43 dias depois, e a da R2, 21 dias depois.

| Desvio | Causa |
|---|---|
| O aceite da R1 e da R2 só ficou completo semanas depois da publicação | Uma história só é fechada depois do aceite do PO ([Ata 08](../atas-reunioes/Ata-08-EPS-2026-10-02-PO.md)). O formulário único de aceite ficou sem resposta, o risco R06 se concretizou, e o PO começou a responder em 11/11 ([Ata 11](../atas-reunioes/Ata-11-EPS-2026-10-30-PO.md), [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md)) |
| As sprints 4 e 5 terminaram com histórias sem aceite | A história só é fechada com o aceite formal do PO. Além disso, parte das histórias passou da sprint em que foi estimada para a seguinte, com várias abertas ao mesmo tempo ([Ata 14](../atas-reunioes/Ata-14-EPS-2026-11-23-PO.md)) |

## Escopo

**Tabela 4:** Histórias e pontos planejados e realizados

| Release | Histórias planejadas | Aceitas | Em Aceitação PO | Não concluídas | Pontos planejados | Aceitos | Em Aceitação PO | Não concluídos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 | 2 | 2 | 0 | 0 | 21 | 21 | 0 | 0 |
| R2 | 6 | 6 | 0 | 0 | 40 | 40 | 0 | 0 |
| R3 | 17 | 1 | 7 | 9 | 146 | 8 | 54 | 84 |
| **Semestre** | **25** | **9** | **7** | **9** | **207** | **69** | **54** | **84** |

**Fonte:** ZenHub, com os dados de 29/11/2026

**Interpretação.** No semestre, 9 das 25 histórias foram aceitas, e outras 7 estão em Aceitação PO,
entregues e sem o aceite formal. A diferença se concentra na R3.

| Desvio | Causa |
|---|---|
| A R3 planejou 146 pontos, contra 21 da R1 e 40 da R2, e os pontos aceitos ficaram bem abaixo do planejado | As histórias que completam o MVP ficaram concentradas na R3, e o compromisso por sprint ficou muito acima da velocidade medida: a Sprint 5 começou com 207 pontos. O planejamento pela capacidade, decidido na R2, não foi cumprido nas sprints 4 e 5 ([decisões da R3](decisoes-gerenciais-r3.md), D-R3-01 e D-R3-04) |
| A exclusão de paciente e de exame virou marcação, e a remoção de contas saiu da R3 | O cliente definiu que um exame finalizado não pode ser apagado ([Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md)), e o escopo foi fechado com o PO em 16/11 ([Ata 13](../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md)) |
| O cadastro e o login (#5 e #6) aparecem na R1, mas o roadmap previa o aceite na R2 | O painel atribui a história à sprint em que ela foi estimada pela primeira vez. O cadastro e o login foram apresentados como demonstração da R1 e aceitos pelo PO depois, por isso os 100% da R1 não significam aceite dentro do prazo ([roadmap](../processo/roadmap.md), [Ata 08](../atas-reunioes/Ata-08-EPS-2026-10-02-PO.md)) |

## Qualidade

**Tabela 5:** Índice de qualidade (Q) e cobertura de testes por release

| Repositório | Release | Versão medida | Q (meta ≥ 0,80) | Cobertura | Meta de cobertura |
|---|---|---|---:|---:|---|
| APP | R1 | v1.0.0 | 0,91\* | 96,0% | ≥ 85%, atingida |
| APP | R2 | v2.0.0 | 0,96 | 98,3% | ≥ 85%, atingida |
| APP | R3 | v2.1.27 | 0,95 | 97,7% | ≥ 90%, atingida |
| IA | R1 | v0.0.1 | 0,83\* | 0,0% | ≥ 85%, **não atingida** |
| IA | R2 | v2.0.0 | 0,90\* | 95,3% | ≥ 85%, atingida |
| IA | R3 | v2.1.1 | 0,96\* | 95,4% | ≥ 90%, atingida |

\* Índice parcial: calculado sem alguma métrica que não foi medida nessa versão.

**Fonte:** SonarCloud, pelas versões medidas até 29/11/2026

**Interpretação.** O índice Q ficou na faixa adequada em todas as releases, e a cobertura só ficou
abaixo da meta na IA, na R1.

| Desvio | Causa |
|---|---|
| A IA tinha 0% de cobertura na R1 | A única versão medida até a R1, a v0.0.1, tinha só a base do repositório, sem testes ([Qualidade do produto](qualidade-do-produto.md)) |
| O Q e a cobertura do aplicativo caíram um pouco da R2 para a R3 | A base de código mais que dobrou, e o código novo trouxe problemas de manutenibilidade e confiabilidade no SonarCloud ([decisões da R3](decisoes-gerenciais-r3.md)) |

## Como atualizar

- Os números vêm da coleta diária e se atualizam sozinhos no dashboard. Esta página é um retrato
  de 29/11/2026.
- As causas ficam em `analytics-raw-data/desvios_semestre.json`, e o dashboard as mostra abaixo de
  cada dimensão, com as fontes. Ao mudar uma causa, atualize a linha correspondente aqui.

## Histórico de versão

| Versão | Data | Descrição | Autor | Revisor |
|:------:|------|-----------|-------|---------|
| `1.0` | 29/11/2026 | Planejado × realizado do semestre em custo, tempo, escopo e qualidade, com as causas dos desvios | [Cláudio Henrique dos Santos Carvalho](https://github.com/claudiohsc) | |
