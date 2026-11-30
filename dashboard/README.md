# Dashboard Analítico e Gerencial — `2026.2-UNB-FCTE_UNIEURO_MED`

Dashboard de apoio à tomada de decisão gerencial e técnica da disciplina de **Engenharia de Produto de Software (EPS / MDS)** — Universidade de Brasília (UnB - FGA).

---

## Objetivo e Escopo da Release Atual (DA-R1)

O painel consolida os indicadores gerenciais e de processo exigidos para a primeira entrega:

- **Agile EVM (Earned Value Management) por release**: BAC, PRP, RPC, PPC, APC, PV, EV, AC, SPI, CPI, SV, CV e EAC (Sulaiman et al., 2006), calculados para cada release já iniciada (R1, R2, R3 e release final aparecem a partir da data de início). Não há parâmetros de simulação: o painel reflete os dados reais.
- **Velocity**: histórico de pontos entregues por sprint fechada.
- **Burnup e Burndown de pontos**: progresso da release selecionada contra o escopo planejado (PRP) e contra o ritmo ideal.
- **Matriz de Riscos**: Mapa de calor 5x5 (Probabilidade x Impacto) com a escala única do plano de riscos (Baixo 1–5, Médio 6–12, Elevado 15–25), planos de mitigação, riscos concretizados e histórico por sprint.
- **Processo e CI/CD**: Taxa de sucesso de pipelines e tempo mediano de execução (a mediana evita que execuções atípicas distorçam o indicador).
- **Qualidade de Produto**: abre com as quatro características do Plano de Qualidade (segurança, confiabilidade, manutenibilidade e testabilidade) na release escolhida, com a faixa (Adequado, Atenção ou Crítico) e o sentido da mudança em relação à release anterior, por repositório de código (APP/IA). As medidas do SonarCloud (cobertura, bugs, vulnerabilidades, code smells, security hotspots e notas) ficam num bloco de detalhe recolhido. Característica sem dado aparece como n/m, nunca como zero. A regra está em `src/caracteristicas.py`: o valor da release é o último ponto do histórico do SonarCloud até o fim dela, a release em andamento usa o mais recente, as notas A, B e C a E dão as faixas e a cobertura de 90% e 80% dá as da testabilidade. O SonarCloud não separa os testes por nível e os hotspots revisados não são coletados; as duas lacunas aparecem na tela.
- **Planejado × Realizado (DA-R3)**: custo, tempo, escopo e qualidade da R1 à R3, com o que desviou e por quê.
- **Q-Rapids e R1 × R2 (DA-R2)**: índice de qualidade do produto (Q) com métricas, fatores e características por release, indicadores de processo (P1 a P3 e P) e a comparação de velocidade, cobertura e defeitos entre as releases.

---

## Agile EVM por release: fórmulas, unidades e hipóteses

Origem: Sulaiman, Barton e Blackburn (2006), *AgileEVM - Earned Value Management in Scrum Projects*. Cálculo em `src/metrics.py` (`compute_release_evm`).

| Indicador | Fórmula | Unidade |
|---|---|---|
| BAC | orçamento da release (`RELEASES` em `src/config.py`) | R$ |
| PRP | pontos das histórias cotadas nas sprints que terminam na release, cada uma uma vez | pontos de história |
| RPC | pontos entregues nessas sprints: os aceitos (`delivered_sp`) e, conforme o modo, os que estão em Aceitação PO | pontos de história |
| PPC | dias decorridos da release ÷ dias da release | 0 a 1 |
| APC | RPC ÷ PRP | 0 a 1 |
| PV | PPC × BAC | R$ |
| EV | APC × BAC | R$ |
| AC | PPC × BAC (estimado) | R$ |
| SPI e CPI | EV ÷ PV e EV ÷ AC | índice |
| SV e CV | EV − PV e EV − AC | R$ |
| ETC e EAC | (BAC − EV) ÷ CPI e AC + ETC | R$ |

Hipóteses e limites:

- **BAC por release:** os valores de `RELEASES` vêm da seção 5 do Plano de Custos v2.0 (R$ 62.746,77, R$ 12.595,73, R$ 15.744,66 e R$ 3.148,93, somando R$ 94.236,09). Devem ser atualizados junto com o plano, e este é o único lugar a alterar.
- **Sprint e release:** cada sprint é atribuída à release em que termina (data de término em horário de Brasília). Sprints depois da release final ficam de fora.
- **PRP depende da estimativa:** só é confiável se todas as histórias estiverem estimadas no ZenHub. Se o ZenHub pontuar tarefas em vez de histórias, o PRP sai inflado. O painel não conta issues sem estimativa, porque nem toda issue é uma história de usuário.
- **Histórias contadas uma vez:** uma história que passa de uma sprint para a seguinte aparece nas duas no ZenHub. O PRP conta cada uma só uma vez, na release em que foi cotada (a primeira em que aparece com estimativa), com a estimativa da última sprint da release em que aparece. A história que veio de uma release anterior e ainda não terminou não entra de novo no planejado da seguinte, o que mantém o PRP coerente com os pontos aceitos, que voltam à sprint de cotação. Os PRPs das releases somam o escopo total do projeto. Para isso a coleta (`scripts/coleta_zenhub.py`) guarda, por sprint, o id, o número e a estimativa de cada issue (`issues` em `zenhub_analytics.json`). Se o ZenHub recusar esses campos ou o detalhe estiver incompleto, o painel soma o `total_points` das sprints e avisa que o PRP é aproximado.
- **Aceite do PO:** uma história só é fechada depois do aceite do PO (Ata 08), e o ZenHub só conta como entregue a história fechada. No modo "somente aceitas", enquanto o PO não aceita, o RPC, o EV, o SPI e o CPI ficam em zero, o que indica espera de aceite e não necessariamente atraso do time. Veja a seção seguinte.
- **AC estimado:** não há custo real apurado. Por isso o CPI coincide com o SPI até que o custo real seja registrado.
- **Curva de custo do projeto:** o gráfico de linhas da aba de EVM soma as releases e mostra o PV, o AC e o EV acumulados do projeto, de 7 em 7 dias desde o início, nos marcos das releases e em hoje (`curva` em `compute_release_evm`). Em cada data, cada release contribui com PV = PPC × BAC, EV = APC × BAC com o RPC das sprints encerradas até ali, e AC = PV (estimado). A sprint em andamento entra na curva a partir de hoje, como já entra nos cartões, para o último ponto bater com a soma deles (no modo com Aceitação PO, os pontos em aceitação de uma sprint ainda aberta contam hoje). Antes do início de uma release ela não contribui, e depois do fim vale o valor final. A tabela abaixo do gráfico separa o custo da release (BAC) do acumulado do projeto até ela; a R1 é a maior porque inclui a compra dos computadores (Plano de Custos, seção 5).
- **Faixas do SPI e do CPI:** os cartões e o fundo do gráfico seguem a seção 6 do Plano de Custos (`FAIXAS_INDICE_EVM` em `config.py`): Adequado a partir de 0,90, Atenção de 0,80 a 0,89 e Crítico abaixo de 0,80. Release com pontos planejados, nenhum aceito e histórias em Aceitação PO usa a cor neutra e o rótulo "aguardando aceite", porque o zero ali é espera de aceite; sem nada em aceitação, o zero é entrega zero de fato e não leva o rótulo. Enquanto o AC for estimado, SPI e CPI são iguais e o gráfico mostra um índice só; quando divergirem, mostra os dois.

---

## Pontos entregues: aceitos e em Aceitação PO

A equipe decidiu medir também o que já foi entregue e aguarda o aceite: o código está pronto, o APK segue para o PO e para o cliente, e a história fica aberta na coluna **Aceitação PO** do ZenHub até o aceite. O painel guarda as duas partes e a barra lateral ("Pontos entregues") escolhe o que conta:

| Modo | O que entra nos pontos entregues |
|---|---|
| Somente histórias aceitas (fechadas) (padrão) | só os pontos das histórias fechadas (`delivered_story_points` do ZenHub) |
| Aceitas + em Aceitação PO | os aceitos e os pontos das histórias da coluna Aceitação PO |

A escolha vale para tudo que envolve pontos entregues: RPC, APC, EV, SPI e CPI do EVM, o burnup e o burndown, a velocity e, na aba Q-Rapids, o P2 (APC) e a velocidade da comparação entre releases. O PRP, o P3 e o BAC não mudam. Os dois valores aparecem sempre separados nos cartões e na tabela de auditoria (`RPC aceito`, `Em aceitação` e `RPC considerado`), e a lista das histórias em aceitação fica na aba de EVM.

Na aba de EVM, a seção **Aceitas × entregues, lado a lado** mostra os dois modos da release escolhida sem trocar a opção da barra lateral (`comparar_modos` em `src/metrics.py`): RPC, APC, EV, SPI, CPI e a faixa do SPI, mais um gráfico por release com o escopo aceito, o escopo entregue e o prazo decorrido (PPC), todos em porcentagem. A frase de leitura compara o prazo com o escopo: se só o escopo entregue acompanha o prazo, o atraso nos índices vem da espera do aceite do PO e não do desenvolvimento. O PRP, o PPC e o BAC são os mesmos nos dois modos. Sem a coluna Aceitação PO coletada, os dois modos coincidem e o painel avisa.

Regras e hipóteses:

- **Origem.** `scripts/coleta_zenhub.py` grava, para cada issue de cada sprint, o id, o número, a estimativa, a coluna atual (`coluna`) e se está fechada (`fechada`, com a data em `fechada_em`). A coluna é lida de duas formas: perguntando a cada issue onde ela está e, se o ZenHub recusar, perguntando ao workspace quais issues cada coluna guarda e juntando pelo id. O JSON traz `colunas_coletadas` e `colunas_fonte` (`issue` ou `workspace`), e é por esse sinal que o painel distingue "Aceitação PO vazia" de "coluna nunca coletada". A regra de quais colunas contam está em `COLUNAS_ACEITACAO` (`src/config.py`), e a leitura em `src/aceitacao.py`. A comparação ignora acento, caixa e espaços.
- **Contada uma vez.** Uma história que passa de uma sprint para a seguinte aparece nas duas, porque o ZenHub leva adiante o que não fechou. Ela conta uma vez, na sprint em que foi cotada, a primeira em que aparece com estimativa, com a estimativa mais recente. O que a equipe entregou numa sprint conta nela, ainda que o PO só aceite depois, e por isso a velocity de cada sprint já inclui o que espera aceite no modo com Aceitação PO. A hipótese, confirmada pela equipe em 16/11/2026, é que a história foi entregue na sprint em que foi cotada; a coleta não guarda o histórico de colunas, então o painel não separa a história que ficou mais de uma sprint em andamento.
- **Só histórias.** A coluna também guarda pull requests, que o ZenHub trata como issues. Só entra a issue com estimativa maior que zero, o que deixa de fora os PRs e as tarefas sem estimativa. A mesma regra vale para a lista manual.
- **Aceite depois do fim da sprint.** O PO costuma aceitar uma história depois de a sprint em que a equipe a entregou ter terminado, e o ZenHub conta os pontos na sprint em que a história fecha. Como a espera é do aceite e não da entrega, `atribuir_aceites_tardios` (`src/aceitacao.py`) devolve esses pontos à sprint em que a história foi cotada, a primeira em que aparece com estimativa. Só se move a história que está fechada (`fechada`), que continua na coluna Aceitação PO, e cujo fechamento (`fechada_em`) caiu depois do fim dessa sprint. A sprint em que ela fechou perde os pontos e a de origem os ganha, o que mantém o total do projeto, mas move pontos entre releases. Se o ZenHub tirou a história da lista da sprint em que ela fechou (aconteceu com a #8 e a #46, aceitas em 16/11 depois do fim da Sprint 4), ninguém contou os pontos, e a sprint de origem os recebe sem tirar de outra. História fechada dentro da própria sprint, ou que não passou pela Aceitação PO, não muda de lugar. O histórico de velocity é um gráfico de linhas e mostra esses pontos à parte, numa linha verde pontilhada, e a aba de EVM lista as histórias movidas. Exemplo: as histórias aceitas pelo PO em 11/11, já na Sprint 5, contam nas Sprints 1 a 4, em que foram cotadas (21, 11, 21 e 8 pontos na coleta de 16/11), e a história cotada na Sprint 2 que ainda espera o aceite conta na Sprint 2 no modo com Aceitação PO.
- **Estado da história.** A coleta passou a pedir `state` e `closedAt` de cada issue e a gravar `fechada` (o estado é `CLOSED`) e `fechada_em`. Sem eles (o ZenHub recusar os campos ou um JSON anterior a essa coleta), nada é movido e uma história fechada que ficou na coluna Aceitação PO volta a contar como à espera do aceite. Com eles, a história fechada deixa de contar duas vezes, como aceita e como aguardando. A regra supõe que a história só fecha depois do aceite do PO (Ata 08); uma história fechada sem aceite sairia da espera do aceite. Quando a coleta não traz `fechada`, a aba de EVM mostra um aviso (`aviso_estado_nao_coletado`), para ninguém ler o valor duplicado como se estivesse certo. A API do ZenHub aceitou o campo `state` na revisão do PR #123; o `closedAt` ainda não foi conferido, e sem ele só o retorno do aceite tardio à sprint de origem deixa de funcionar.
- **Retrato do momento.** A coluna é lida na hora da coleta. Quando o PO aceita, a história fecha e passa a contar como aceita; se ele a devolve, ela sai dos pontos entregues. Por isso o valor do modo "entregues" pode cair.
- **Sem a coluna coletada.** Se o ZenHub recusar as duas formas, a coleta volta às consultas anteriores, imprime no log os campos que a API realmente tem (`Esquema: campos de Issue: ...`) e o painel avisa que a coluna não foi coletada: os dois modos mostram o mesmo valor, sem inventar dado. Como alternativa, o arquivo `analytics-raw-data/aceitacao_po_manual.json`, no formato `{"issues": [7, 8]}`, com os números das issues que estão na coluna, é usado somente nessa situação. Ele precisa ser mantido à mão e não deve listar histórias já fechadas, que contariam duas vezes.
- **Leitura.** O modo "entregues" mostra trabalho entregue, mas ainda não validado. Ao apresentar um número, cite o modo.

## Planejado × realizado do semestre

A segunda aba, depois do Canvas Analytics, compara o planejado e o realizado da R1 à R3 (`src/semestre.py`). As fórmulas, as
unidades e os limites estão em `docs/metricas/medidas-do-dashboard.md`.

- **Custo:** soma do Agile EVM das três releases, com a curva acumulada.
- **Tempo:** publicação da tag no APP contra a data da release (`TAGS_DAS_RELEASES`), e data do
  aceite completo contra o fim de cada release e sprint.
- **Escopo:** histórias e pontos planejados, aceitos, em Aceitação PO e não concluídos. Os pontos
  são os do EVM.
- **Qualidade:** Q e cobertura por release contra as metas (`METAS_COBERTURA`).
- **Causas:** texto da equipe em `analytics-raw-data/desvios_semestre.json`, com `dimensao`
  (`custo`, `tempo`, `escopo` ou `qualidade`), `desvio`, `causa` e `fontes`.

Sem `zenhub_analytics.json`, a aba não compara nada, para não calcular desvio sobre dado de exemplo.

A página `docs/metricas/planejado-x-realizado.md` do site usa os mesmos cálculos: os trechos
`<!-- gerado:nome -->` são preenchidos na montagem do site (`src/pagina_semestre.py` e
`scripts/hook_mkdocs_semestre.py`), e o workflow de publicação roda de novo depois da coleta diária.

---

## Tecnologias Utilizadas

- **Linguagem**: Python 3.10+
- **Interface**: [Streamlit](https://streamlit.io/)
- **Visualização de Dados**: [Plotly](https://plotly.com/python/)
- **Manipulação de Dados**: [Pandas](https://pandas.pydata.org/)

---

## Como Executar Localmente

### 1. Pré-requisitos
- Python 3.10 ou superior instalado.
- Gerenciador de pacotes `pip`.

### 2. Passo a Passo

```bash
# 1. Navegue até a pasta do dashboard
cd dashboard

# 2. Crie um ambiente virtual (recomendado)
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor Streamlit
streamlit run dashboard.py
```

O dashboard estará disponível em: `http://localhost:8501`.

---

## Estrutura do Projeto

```text
dashboard/
├── dashboard.py                  # Ponto de entrada do Streamlit
├── requirements.txt              # Dependências do projeto
├── README.md                     # Documentação de execução e arquitetura
└── src/
    ├── __init__.py
    ├── config.py                 # Configurações globais e paleta visual
    ├── theme.py                  # Componentes visuais e injeção de CSS
    ├── data_layer.py             # Leitura resiliente de JSONs
    ├── metrics.py                # Modelagem matemática de EVM e Riscos
    ├── aceitacao.py              # Histórias em Aceitação PO e os pontos entregues por modo
    ├── qualidade.py              # Q-Rapids: métricas m1 a m8, fatores, características e índice Q
    ├── processo.py               # Indicadores de processo e comparação R1 × R2
    ├── semestre.py               # Planejado × realizado do semestre (DA-R3)
    ├── pagina_semestre.py        # Tabelas da página do planejado × realizado no site
    ├── canvas.py                 # Canvas Analytics (DA-R3): blocos, questões, metas, tarefas e achados por release
    ├── canvas_html.py            # Apresentação do Canvas Analytics em HTML, nos temas claro e escuro
    └── templates.py              # Utilitários de apresentação, incluindo as tabelas da aba Q-Rapids
└── tests/
    ├── test_semestre.py          # Testes dos cálculos e das tabelas do planejado × realizado
    ├── test_aba_semestre.py      # Testes da aba Planejado × Realizado
    ├── test_pagina_semestre.py   # Testes da página gerada para o site
    ├── test_qualidade.py         # Testes das fórmulas do Plano de Qualidade
    ├── test_processo.py          # Testes dos indicadores de processo
    ├── test_aceitacao.py         # Testes das histórias em Aceitação PO
    ├── test_aceitacao_dados.py   # Testes da leitura dos dados e do processo nos dois modos
    ├── test_metrics_modo.py      # Testes do EVM nos dois modos de pontos entregues
    ├── test_data_layer_qrapids.py  # Testes da leitura resiliente dos dados da aba Q-Rapids
    ├── test_templates_qrapids.py   # Testes das tabelas e dos formatos da aba Q-Rapids
    └── test_canvas.py            # Testes do Canvas Analytics: achados, limiares, HTML e a aba
```

Os módulos `qualidade.py` e `processo.py` não dependem do Streamlit:

- `qualidade.avaliar_repositorio("APP")` devolve, para cada versão, as métricas com os
  arquivos fora do limiar e a agregação, e `qualidade.por_marco()` escolhe a versão de
  cada release;
- `processo.indicadores_por_release()` devolve os indicadores de processo P1 a P3 e o
  índice P de cada release, e `processo.comparativo()` devolve a velocidade, a
  cobertura e os defeitos de cada release, a comparação R1 × R2 que o cronograma pede
  para o DA-R2.

### Aba "Canvas Analytics" (DA-R3)

É a primeira aba e a síntese do semestre, no formato do **Software Analytics Canvas** de Choma et al.
(SEKE 2019, DOI 10.18293/SEKE2019-146). Cada cartão é uma questão-chave (escopo, tempo, custo,
qualidade do produto, segurança e confiabilidade, testabilidade, processo e fluxo, riscos e pessoas),
com os blocos do canvas e as perguntas-guia da Figura 1 do artigo: fontes de dados, coleta de dados,
achados, metas incrementais e limiares de qualidade (mínimo e meta). No fim vêm a evolução de cada índice
da R1 à R3 e o bloco de implementação do analytics (a fazer, em andamento, feito e impedimentos). A explicação está em
[`docs/metricas/canvas-analytics.md`](../docs/metricas/canvas-analytics.md).

- **O que é calculado e o que é escrito.** Os achados vêm de `canvas.montar()`, com os mesmos dados das
  outras abas (`comparar_modos`, `get_qrapids_data`, `get_caracteristicas_data` e `get_risks_history`) e da
  cobertura de cada versão (`get_coberturas_por_versao`), lida na versão de cada release, como o índice Q.
  As questões, as fontes, as metas, as leituras e as tarefas são escritas pela equipe em `QUESTOES` e
  `TAREFAS`, em `canvas.py`, com a data da revisão em `REVISADO_EM`.
- **Sempre as aceitas.** O canvas conta só as histórias aceitas, como o Agile EVM; o valor com as em
  Aceitação PO aparece ao lado quando é diferente. O modo da barra lateral não muda o canvas.
- **Limiares dos planos.** Os limiares numéricos vêm das constantes que as outras abas já usam: faixas do
  SPI e do CPI (`FAIXAS_INDICE_EVM`, Plano de Custos), faixas do Q-Rapids (`FAIXA_ATENCAO` e
  `FAIXA_ADEQUADA`, Plano de Qualidade), cobertura de 80% e 90% e a escala única de riscos.
- **Não medido não é zero.** Release sem dado aparece como `n/m`; pessoas aparece inteira como não medida,
  porque a autoria por integrante ainda não é coletada.
- **Tema claro e escuro.** O HTML do canvas herda a cor do texto do tema, e os gráficos não fixam cores de
  texto, para a aba funcionar nos dois temas.

### Aba "Q-Rapids e R1 × R2"

A aba tem três seções: **Qualidade do Produto**, **Processo** e **Comparação entre Releases**. O fluxo respeita a separação entre camadas:

1. `data_layer.get_qrapids_data()` lê `analytics-raw-data/` e chama `qualidade.py` e `processo.py`. Cada cálculo é protegido: se um `.json` estiver malformado, só aquela parte volta vazia e o restante da aba continua.
2. `templates.py` monta as tabelas, formata os índices e escolhe a cor pela faixa do Plano de Qualidade.
3. `dashboard.py` (`render_qrapids_tab`) só apresenta.

Decisões de leitura:

- **Sem dados de exemplo.** Diferente das outras abas, esta não usa dado simulado, porque um índice inventado seria lido como resultado real. Sem os arquivos, a aba avisa que ainda não há coleta.
- **Não medido não é zero.** Métrica sem dado aparece como `n/m`, e o gráfico por versão interrompe a linha em vez de cair a zero. Valor parcial leva um asterisco.
- **Marcos sem versão.** Se um repositório não tem versão nova medida para uma release que já passou ou está em curso (hoje, a IA na RM1 e na R2), a aba avisa quais marcos ficaram sem medição.
- **Causa de cada nota.** A seção "De onde vem cada nota" lista os arquivos fora do limiar de cada métrica, para a análise de causa que o plano pede.
- **Validação pendente.** Os limiares, os pesos e os indicadores de processo são proposta do time e aguardam o professor. Para mudar um limiar, altere a constante em `qualidade.py` e a aba acompanha.

Para conferir os valores e rodar os testes, a partir desta pasta:

```bash
python3 -m src.qualidade
python3 -m src.processo
python3 -m unittest discover tests
```

---

## Origem dos Dados (`analytics-raw-data/`)

O dashboard lê os arquivos `.json` em `../analytics-raw-data/`:
- `zenhub_analytics.json`: Dados de sprints (pontos planejados e entregues por sprint, e por issue o id, o número, a estimativa e a coluna).
- `aceitacao_po_manual.json` (opcional): números das issues em Aceitação PO, usado só quando a coleta não trouxe a coluna.
- `GitHub_API-Releases-*.json`: tags publicadas, com a data, usadas no tempo das releases.
- `desvios_semestre.json`: causas dos desvios do planejado × realizado, escritas pela equipe.
- `riscos_analytics.json`: classificação atual dos riscos (probabilidade, impacto, ação).
- `riscos_historico.json`: revisões de riscos por sprint realizada e riscos concretizados (data, impacto e resposta). Revisões com data futura são descartadas.
- `GitHub_API-Runs-*.json`: Histórico de execuções das GitHub Actions.
- `Sonar_API-Measures-*.json`: Métricas de qualidade de produto do SonarCloud (APP/IA).

> Caso os arquivos ainda não tenham sido extraídos no ambiente local, o dashboard utiliza estruturas iniciais estruturadas para permitir a execução imediata.
