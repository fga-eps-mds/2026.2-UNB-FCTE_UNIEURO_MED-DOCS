# Planejado × realizado do semestre

Esta página compara o planejado e o realizado do semestre, da R1 à R3, em custo, tempo, escopo
e qualidade, como pede o DA-R3. As tabelas e as leituras são geradas a cada publicação do site, com
os dados coletados em <!-- gerado:coleta -->. O dashboard mostra a mesma comparação na aba
**Planejado × Realizado**.

Salvo indicação, os pontos entregues são só os das histórias **aceitas** (fechadas depois do aceite
do PO). A origem e a fórmula de cada medida estão em
[Medidas do dashboard](medidas-do-dashboard.md#planejado-x-realizado-do-semestre).

As causas dos desvios foram redigidas com apoio de IA generativa (Claude), a partir das atas, do
roadmap, dos planos e das decisões gerenciais, e aceitas pela equipe.

## Custo

**Tabela 1:** EVM por release e acumulado do semestre

<!-- gerado:custo -->

**Fonte:** dashboard do projeto, aba "Planejado × Realizado"

**Tabela 2:** Desvios de custo e causas

<!-- gerado:desvios_custo -->

## Tempo

**Tabela 3:** Datas planejadas e realizadas das releases

<!-- gerado:tempo_releases -->

**Fonte:** tags do MED-APP no GitHub e issues do ZenHub

**Tabela 4:** Sprints e aceite das histórias estimadas em cada uma

<!-- gerado:tempo_sprints -->

**Fonte:** ZenHub

Os nomes das sprints são os do ZenHub, que não coincidem com a numeração do
[roadmap](../processo/roadmap.md). A Sprint 6 termina depois de 30/11 e só tem histórias que vieram
das anteriores.

<!-- gerado:tempo_leitura -->

**Tabela 5:** Desvios de tempo e causas

<!-- gerado:desvios_tempo -->

## Escopo

**Tabela 6:** Histórias e pontos planejados e realizados

<!-- gerado:escopo -->

**Fonte:** ZenHub

**Tabela 7:** Desvios de escopo e causas

<!-- gerado:desvios_escopo -->

## Qualidade

**Tabela 8:** Índice de qualidade (Q) e cobertura de testes por release

<!-- gerado:qualidade -->

**Fonte:** SonarCloud, pelas versões medidas até a data de cada release

**Tabela 9:** Desvios de qualidade e causas

<!-- gerado:desvios_qualidade -->

## Como atualizar

- Os números vêm da coleta diária. O site é publicado de novo depois de cada coleta, e o dashboard
  lê os mesmos arquivos.
- As causas ficam em `analytics-raw-data/desvios_semestre.json`, e a página e o dashboard as leem de
  lá. As frases de interpretação são montadas a partir dos números.

## Histórico de versão

| Versão | Data | Descrição | Autor | Revisor |
|:------:|------|-----------|-------|---------|
| `1.0` | 29/11/2026 | Planejado × realizado do semestre em custo, tempo, escopo e qualidade, com as causas dos desvios | [Cláudio Henrique dos Santos Carvalho](https://github.com/claudiohsc) | |
