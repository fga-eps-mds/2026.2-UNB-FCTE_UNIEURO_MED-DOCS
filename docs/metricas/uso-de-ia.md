# Retrospectiva do uso de IA no projeto

## 1. Objetivo

Esta página é a retrospectiva crítica do uso de IA generativa no semestre, pedida no DA-R3:
onde a IA ajudou, onde errou e o que exigiu julgamento humano. Ela reúne a coletânea de
pedidos e saídas que o [Relatório de Encerramento](../processo/relatorio-de-encerramento.md#como-usamos-ia-neste-semestre)
resume e junta os registros de uso crítico da
[R2](decisoes-gerenciais-r2.md#uso-critico-de-ia-na-analise) e da
[R3](decisoes-gerenciais-r3.md#uso-critico-de-ia-na-analise).

As mesmas saídas estão em `analytics-raw-data/uso_de_ia.json`, que alimenta a aba **Uso de IA**
do dashboard. Para acrescentar uma saída, edite o arquivo e esta página no mesmo PR.

## 2. Como a IA foi usada

Usamos IA generativa (Claude) como ferramenta auxiliar, em três frentes:

- **Desenvolvimento do aplicativo**, com uma abordagem de SDD (*Spec-Driven Development*): a
  especificação da história orienta o trabalho com a IA. O Claude Code segue o `CLAUDE.md`
  do MED-APP e prepara o trabalho, mas não faz push, não abre nem aprova PR e não mescla sem
  a confirmação de uma pessoa.
- **Análise das métricas e decisões gerenciais**, rodando o próprio código do dashboard.
- **Documentação**, incluindo o Código de Conduta, o manual de instalação e as descrições de PR.

**Tabela 1:** Onde a IA foi usada

| Área | Como a IA foi usada | Onde fica o registro |
|---|---|---|
| Código do aplicativo | Implementação de histórias, como a sincronização entre tablets (#118) | Seção 4.3 |
| Testes | Testes unitários, de integração e de sistema escritos junto com o código | Seção 4.3 |
| Revisão de PR | Revisão de código, de LGPD e de testes antes da revisão por um colega | `.claude/agents/` do MED-APP |
| Métricas e dashboard | Q-Rapids, indicadores de processo, EVM e características | Seções 4.1 e 4.2 |
| Decisões gerenciais | Redação e revisão das decisões da R2 e da R3 | Seções 4.1 e 4.2 |
| Documentação | Código de Conduta, manual de instalação (#139) e páginas do site | [Relatório de Encerramento](../processo/relatorio-de-encerramento.md#como-usamos-ia-neste-semestre) |
<!-- Confirmar com a equipe: o uso no repositório IA (treino do modelo) e nas atas. -->

Artefatos do MED-APP que mostram o uso planejado da IA:

- `CLAUDE.md`: as regras da disciplina e do produto que a IA segue em toda sessão;
- `.claude/agents/revisor-testes.md` e `.claude/agents/revisor-lgpd.md`: revisores
  automáticos usados antes do PR;
- `.claude/commands/nova-historia.md`: o fluxo de uma história, com paradas para aprovação humana.

!!! info "O rastro formal subestima o uso"
    Até 30/11/2026, só 1 de 404 commits do APP e 7 de 294 do DOCS tinham coautoria da IA, e
    só 1 de 99 PRs do APP e 3 de 74 do DOCS traziam a marca "Generated with Claude Code".
    Essas marcas costumam ser apagadas ao commitar. O uso real aparece nos registros desta página.

## 3. Método

- **Saídas registradas na hora:** as tabelas de uso crítico da R2 e da R3, feitas quando as
  decisões foram escritas.
- **Exemplos do desenvolvimento:** trechos reais das sessões do Claude Code, com o pedido
  feito, a resposta e a decisão, sem dados pessoais nem de pacientes.
- **Rastro nos repositórios:** commits com `Co-Authored-By: Claude` e PRs com a marca
  "Generated with Claude Code", contados em 30/11/2026.
<!-- Acrescentar o levantamento com a equipe: data e forma (formulário, Discord, reunião). -->

As decisões usam o mesmo vocabulário das páginas da R2 e da R3: **Aceita** (entrou como veio),
**Rejeitada** (descartada), **Rejeitada na revisão** (descartada quando um colega revisou) e
**Corrigida** (entrou depois de um ajuste).

## 4. Saídas da IA aceitas e rejeitadas

### 4.1 Análise da R2

**Tabela 2:** Saídas da IA na análise da R2

| Saída da IA | Decisão | Como foi conferida |
|---|---|---|
| Implementação das fórmulas m1 a m8 e da agregação do plano de qualidade | Aceita | Testes automatizados, alteração proposital das regras para ver os testes falharem e recálculo independente de uma versão |
| Coleta dos problemas do SonarCloud por branch e da branch de cada release | Aceita | Branch de cada release conferida pelo histórico do git |
| Afirmação de que m7 e m8 subiram da R1 para a R2 porque os problemas foram corrigidos | Rejeitada | A lista de arquivos mostrou os mesmos problemas abertos; os valores subiram porque o código cresceu |
| Sugestão de usar os limiares do notebook de 2026.1 (85% de cobertura e 300 s por teste) | Rejeitada | O time manteve os limiares do próprio plano, que seguem para validação do professor |
| Afirmação de que o notebook do professor era obrigatório no DA-R2 e de que as decisões valiam 30% da nota | Rejeitada | Não consta no plano de ensino nem no cronograma de 2026.2; veio de documentos de times de 2026.1 |
| Contagem de 0 defeitos quando o arquivo de bugs ainda não tinha sido coletado | Rejeitada | Corrigida para "não medida", como manda o princípio do plano de qualidade |
| Ação original da D-R2-01 (enviar o APK e o formulário aos *Product Owners*) | Rejeitada | O time lembrou que os formulários já tinham sido enviados; a ação foi trocada pelo aceite ao vivo e pelo registro do risco |

**Fonte:** [Decisões gerenciais da R2](decisoes-gerenciais-r2.md#uso-critico-de-ia-na-analise)

### 4.2 Análise da R3

**Tabela 3:** Saídas da IA na análise da R3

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

**Fonte:** [Decisões gerenciais da R3](decisoes-gerenciais-r3.md#uso-critico-de-ia-na-analise)

### 4.3 Desenvolvimento do aplicativo

**Tabela 4:** Pedidos e saídas da IA no desenvolvimento

| Pedido | Saída da IA | Decisão | Como foi conferida |
|---|---|---|---|
| "Qual seria o conflito?" (superusuário na #118) | Mostrou que uma troca de senha desfaria a promoção e propôs regras | Corrigida | A equipe definiu a regra: o superusuário vence sempre, e o resto do cadastro segue a versão mais recente |
| "Rode a formatação" | O formatador mudou o fim de linha de 13 arquivos não editados | Rejeitada | O `git diff` mostrou conteúdo idêntico; os arquivos foram restaurados antes do commit |
<!-- Acrescentar os exemplos de cada integrante, sem dados pessoais nem de pacientes,
     aqui e em analytics-raw-data/uso_de_ia.json. -->

**Fonte:** sessões do Claude Code no MED-APP e no MED-DOCS, novembro de 2026

### 4.4 Resumo

**Tabela 5:** Decisões sobre as 17 saídas registradas

| Frente | Aceita | Rejeitada | Rejeitada na revisão | Corrigida | Total |
|---|---|---|---|---|---|
| Análise da R2 | 2 | 5 | 0 | 0 | 7 |
| Análise da R3 | 1 | 3 | 2 | 2 | 8 |
| Desenvolvimento | 0 | 1 | 0 | 1 | 2 |
| **Total** | **3** | **9** | **2** | **3** | **17** |

Só 3 das 17 saídas (18%) entraram como vieram. O número não mede a qualidade da IA: as tabelas
registram sobretudo as saídas que deram trabalho, e o uso rotineiro que deu certo quase não
deixou registro. Ele mostra, porém, que nenhuma saída podia entrar sem conferência.

## 5. Onde a IA errou

Juntando as três tabelas, os erros se repetem em três padrões:

- **Afirmar sem conferir.** A causa da subida de m7 e m8, as evidências "nunca medidas" e a
  contagem de PRs. A IA acertou quando consultou o código, o histórico ou o repositório, e
  errou quando supôs.
- **Trazer contexto de outro lugar.** Os limiares do notebook de 2026.1 e o "notebook
  obrigatório", vindos de documentos de times de outro semestre.
- **Ler um número além do que ele mede.** O zero de defeitos sem a coleta e o EAC lido como
  previsão de custo.

## 6. O que exigiu julgamento humano

- **Separar produto, gestão e técnica:** o primeiro superusuário é decisão do PO; a troca do
  preparo da imagem é gestão de riscos.
- **Decisões de produto:** que dados viajam na sincronização e as regras de conflito.
- **O contexto que a IA não tinha:** os formulários já enviados aos POs e o aceite de 11/11,
  que já estava na D-R2-01.
- **LGPD:** o que pode aparecer num print, num log ou num prompt.
- **Aceite:** só o PO aceita uma história.

## 7. Salvaguardas adotadas

- A IA **prepara, e uma pessoa confirma:** ela não faz push, não abre nem aprova PR e não mescla
  (`CLAUDE.md` do MED-APP, regra 9).
- **Toda saída é conferida** antes de entrar no código, no dashboard ou numa página, por
  testes, recálculo ou consulta à fonte.
- **Quem implementa escreve os testes**, e todo PR passa pela revisão de um colega.
- **Nenhum dado real de paciente** em teste, print ou prompt.

## 8. Lições

- **Pedir a fonte junto com a afirmação.** Os erros da seção 5 apareceram quando a IA afirmou
  algo sem consultar o código, o repositório ou o aparelho.
- **Manter a coautoria nos commits.** Sem ela, o uso real não aparece no histórico e não pode
  ser medido.
- **Registrar a saída quando ela acontece.** As tabelas da R2 e da R3 foram escritas na hora e
  trazem a conferência; os pedidos (prompts) dessas análises não foram guardados.
<!-- Completar com a equipe. -->

## Histórico de versões

| Versão | Data | Descrição | Autor(es) | Revisor(es) |
|---|---|---|---|---|
| 1.0 | 30/11/2026 | Retrospectiva crítica do uso de IA no projeto (#143) | [Henrique Galdino Couto](https://github.com/hgaldino05) | [Gabriel Lopes de Amorim](https://github.com/BrzGab) |
