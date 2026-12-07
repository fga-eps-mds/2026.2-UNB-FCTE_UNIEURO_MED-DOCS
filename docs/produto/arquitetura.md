# Arquitetura do Sistema

## 1. Introdução

### 1.1 Finalidade

Este documento descreve a arquitetura do MVP do aplicativo de rastreio cognitivo desenvolvido para a UniEuro. O aplicativo aplica três tarefas de desenho em um tablet Android e usa um modelo de inteligência artificial executado no próprio aparelho para classificar o resultado em normal, comprometimento cognitivo leve (CCL) ou demência. A classificação, a probabilidade e os mapas de calor dos desenhos são apresentados apenas ao profissional de saúde.

O produto ainda não tem nome definido. O cliente ficou de levar o tema ao professor responsável na UniEuro ([Ata 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md), [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md)). Por isso, este documento se refere a ele apenas como "aplicativo". O sufixo MED nos nomes dos repositórios identifica o projeto e não deve ser lido como nome do produto.

### 1.2 Escopo

O documento cobre:

1. visão geral e contexto de uso;
2. estilo arquitetural adotado;
3. visão lógica, com os componentes, os pacotes do aplicativo e as funcionalidades de cada pacote;
4. visão de processos, com o fluxo da avaliação, os estados da avaliação, a sequência da inferência, a sincronização entre tablets e a administração de contas;
5. visão de implementação, com as tecnologias, os repositórios e o contrato com o modelo;
6. visão de implantação, com os dispositivos e artefatos;
7. modelagem de dados, com o MER, o DER e o esquema lógico do banco SQLite, e a integração entre o banco e o modelo de IA.

### 1.3 Fontes

As decisões registradas aqui vêm da [Visão do Produto](visao.md), da [Lean Inception](lean-inception.md), do [Sequenciador](sequenciador.md) e das atas de reunião com o *Product Owner* e o cliente, principalmente as [Atas 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md), [03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md), [04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md) e [06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md).

A [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md) registra as decisões sobre sincronização e acesso do superusuário. As seções [5.4](#54-sincronizacao-entre-tablets), [5.5](#55-acesso-e-administracao-do-superusuario) e [8.6](#86-dados-da-sincronizacao-e-do-superusuario) descrevem a implementação da [Release 3 do MED-APP](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/172).

## 2. Visão geral

Cada tablet Android da pesquisa roda uma instância do aplicativo com seu próprio banco local. Durante a avaliação, o profissional de saúde e o paciente usam o mesmo aparelho em momentos diferentes. O profissional faz login, cadastra o paciente e entrega o tablet. O paciente, ou seu responsável legal, aceita o TCLE e faz os desenhos. Ao final, o profissional recebe o tablet de volta e consulta o resultado.

**Figura 1:** Contexto de uma avaliação em um tablet

![Diagrama de contexto do aplicativo, com o profissional de saúde, o paciente, o tablet e o REDCap](../assets/imagens/arquitetura/contexto-med.svg)

**Fonte:** [Daniel Ferreira Nunes](https://github.com/Mach1r0), 2026.

| Elemento | Papel |
|---|---|
| Profissional de saúde | Cria a própria conta, conduz avaliações, consulta e exporta seus exames e pode iniciar a sincronização após o login. Na prática pode ser médico, enfermeiro ou auxiliar de enfermagem ([Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)) |
| Superusuário | É o perfil do responsável pela pesquisa. Consulta os exames de todos os profissionais disponíveis no tablet, exporta a coleta em XML e administra contas |
| Paciente | Pessoa com 60 anos ou mais que aceita o TCLE e faz os desenhos. Não faz login e não vê o resultado |
| Responsável legal | Assina o TCLE quando o paciente não pode assinar, por exemplo no caso de paciente analfabeto ([Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md)) |
| Aplicativo | Conduz a avaliação, guarda os dados no tablet, executa a inferência, gera o XML e sincroniza registros com outro tablet por ação de um profissional autenticado |
| REDCap | Recebe o XML importado manualmente pela equipe de pesquisa. Não existe integração direta |

## 3. Estilo arquitetural

O aplicativo segue o estilo **monólito modular em camadas**. Esta seção explica esse modelo arquitetural. As visões das seções seguintes mostram como ele se aplica ao aplicativo.

### 3.1 Características

- **Monólito:** cada tablet executa uma instância da mesma aplicação Expo, distribuída em um único APK. A comunicação entre tablets ocorre por troca direta de registros, sem backend.
- **Modular:** o código é dividido em módulos por responsabilidade do negócio, incluindo acesso, avaliação, captura, inferência, exportação, sincronização e administração de contas. O módulo `db` concentra a persistência.
- **Em camadas:** os componentes são organizados em quatro camadas (apresentação, aplicação, domínio e processamento e infraestrutura local), e cada camada só depende das camadas abaixo dela. As telas, por exemplo, usam os módulos de `src` e não acessam o banco diretamente.

O repositório de IA não é um serviço do sistema. Ele é um projeto de treino que roda fora do tablet e gera um artefato, o arquivo do modelo, que é empacotado no aplicativo. Em execução, o modelo é apenas mais um recurso local do monólito.

### 3.2 Módulos e camadas

| Módulo | Componentes | Camadas |
|---|---|---|
| `acesso` | Acesso e sessão | Aplicação |
| `superusuario` | Autorização administrativa e gestão de contas | Aplicação |
| `sincronizacao` | Preparação, validação e aplicação dos dados recebidos | Aplicação |
| `avaliacao` | Orquestrador da avaliação, Catálogo de tarefas | Aplicação |
| `captura` | Captura do traçado, Imagem e preparo | Domínio e processamento |
| `inferencia` | Motor de inferência, Resultado | Domínio e processamento |
| `exportacao` | Exportador XML | Infraestrutura local |
| `med-nearby` | Transporte de dados entre tablets próximos | Infraestrutura local |
| `db` | Persistência (SQLite) | Infraestrutura local |

As interfaces do profissional e do paciente ficam na pasta `app` e formam a camada de apresentação. O artefato do modelo fica em `assets/modelo` e é carregado pelo módulo `inferencia`. As figuras de referência do catálogo de tarefas ficam em `assets/tarefas`.

### 3.3 Justificativa

| Alternativa | Motivo da escolha ou do descarte |
|---|---|
| Monólito modular em camadas | Adotado. Cada aparelho executa o aplicativo de forma autônoma, com instalação por APK. A divisão em módulos permite desenvolver as funcionalidades e o transporte local de forma independente |
| Cliente-servidor ou microsserviços | Descartados. Exigiriam servidor e rede, o que contraria a restrição de funcionamento offline e traria custo de infraestrutura que ninguém assumiria ([Ata 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md), [Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)) |
| API local dentro do tablet | Descartada. Não traria ganho que justificasse a complexidade ([Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)) |
| Monólito sem divisão em módulos | Descartado. Misturaria telas, regra da avaliação, inferência e persistência, dificultando a troca do modelo e do runtime, que ainda estão em definição |

A separação em módulos também prepara o aplicativo para mudanças previstas: o runtime do modelo e a estratégia de pré-processamento podem mudar sem afetar as telas nem o fluxo da avaliação, desde que o contrato da [seção 6.3](#63-contrato-entre-aplicativo-e-modelo) seja mantido.

## 4. Visão lógica

A visão lógica mostra como o aplicativo está dividido em componentes e quais dependências existem entre eles. Não existe backend separado: todos os componentes rodam dentro do aplicativo Expo, no tablet. A divisão em quatro camadas mantém as interfaces separadas da regra da avaliação e isola o motor de inferência, que depende do trabalho do repositório de IA.

**Figura 2:** Componentes do fluxo de avaliação do MVP

![Arquitetura-alvo do MVP organizada em componentes lógicos](../assets/imagens/arquitetura/componentes-med-v2.svg)

**Fonte:** [Daniel Ferreira Nunes](https://github.com/Mach1r0), 2026.

| Camada | Componente | Responsabilidade |
|---|---|---|
| Apresentação | Interface do profissional | Cadastro, login, dados do paciente, resultado, registro das instruções dadas e exportação |
| Apresentação | Interface do paciente | TCLE, instrução de cada tarefa, área de desenho, botão de desistência e encerramento sem resultado |
| Apresentação | Área do superusuário e tela de sincronização | Expõem as ações administrativas e os transportes de sincronização |
| Aplicação | Acesso e sessão | Autenticação local, identificação do perfil do profissional e bloqueio da área do profissional enquanto o paciente usa o tablet |
| Aplicação | Administração de contas | Autoriza consulta de contas, criação de superusuário, redefinição de senha e desativação de médico |
| Aplicação | Serviço de sincronização | Prepara e valida pacotes, aplica as regras de conciliação e resume o resultado da troca |
| Aplicação | Orquestrador da avaliação | Controla a ordem das tarefas, os estados da avaliação e a desistência |
| Aplicação | Catálogo de tarefas | Instruções e figuras de referência das três tarefas |
| Domínio e processamento | Captura do traçado | Registra pontos, tempo, apagamentos e as métricas da caneta disponíveis no aparelho |
| Domínio e processamento | Imagem e preparo | Gera a imagem final e converte as três imagens no formato de entrada do modelo |
| Domínio e processamento | Motor de inferência | Carrega o modelo embarcado e devolve a classe prevista, a probabilidade de cada classe e um mapa de calor por desenho |
| Domínio e processamento | Resultado | Organiza a classe, as probabilidades e os mapas de calor para a interface do profissional |
| Infraestrutura local | Persistência (SQLite) | Leitura e gravação dos dados no banco SQLite |
| Infraestrutura local | Transporte da sincronização | Conexão direta via Nearby Connections ou troca manual por arquivo cifrado |
| Infraestrutura local | Artefato do modelo | Arquivo do modelo exportado do PyTorch, empacotado no aplicativo |
| Infraestrutura local | Exportador XML | Monta o arquivo XML quando o profissional pede |

### 4.1 Pacotes e funcionalidades

O diagrama de pacotes mostra como os componentes da Figura 2 estão organizados no código, camada por camada, e de quais pacotes cada um depende. As setas descem: cada camada só usa as camadas abaixo dela, e as telas chegam ao banco só pela composição de cada funcionalidade.

**Figura 3:** Pacotes do MVP em 10/10/2026

![Diagrama de pacotes do MED-APP, organizado nas camadas de apresentação, aplicação, domínio e processamento e infraestrutura local, e do MED-IA, que gera o arquivo do modelo](../assets/imagens/arquitetura/diagrama-pacotes-v2.png)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026.

A Figura 3 mostra os pacotes previstos em 10/10/2026. A tabela abaixo registra a situação de cada pacote na branch `develop` do `MED-APP` em 01/12/2026, ao fim da R3.

| Camada | Pacote | Funcionalidade | Histórias | Situação |
|---|---|---|---|---|
| Apresentação | `app` | Rotas das telas: login, cadastro, configuração do administrador, início, novo exame, TCLE, desenho, resultado, sincronização e área administrativa | — | Em uso |
| Aplicação | `features/auth` | Cadastro, login, sessão com perfil, recuperação de senha e troca da senha provisória | APP #5, #6, #48, #122 | Em uso |
| Aplicação | `features/superusuario` | Configuração inicial do administrador, área administrativa e gestão de contas | APP #49, #119, #122 | Em uso na R3 |
| Aplicação | `features/sincronizacao` | Troca de registros, validação de pacotes e conciliação | APP #118 | Em uso na R3 |
| Aplicação | `features/home` | Tela inicial, consultas filtradas pelo perfil e atalhos para sincronização e administração | APP #46, #49, #59, #118, #119 | Em uso na R3 |
| Aplicação | `features/avaliacao` | Registro do atendimento, TCLE, fluxo da avaliação, desistência e marcação do exame | APP #7, #21, #25 | Em uso |
| Aplicação | `features/settings` | Consulta, edição e desativação da conta | APP #5 | Em uso |
| Aplicação | `features/acessibilidade` | Ajustes de exibição usados durante o teste | — | Em uso |
| Domínio e processamento | `features/captura` | Registro do traçado e geração da imagem de cada desenho | APP #10, #23 | Em uso |
| Domínio e processamento | `features/inferencia` | Preparo dos desenhos e execução do modelo embarcado com o ONNX Runtime | APP #12, #13 | Em uso ([APP PR #157](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/157)) |
| Domínio e processamento | `features/resultado` | Resultado do modelo e mapa sobre cada desenho, para o profissional | APP #14 | Em uso |
| Domínio e processamento | `features/shared` | Regras comuns de CPF, nome e busca | — | Em uso |
| Infraestrutura local | `db` | Migrações, repositórios, proteção do CPF, cifra do banco e registro das alterações para a sincronização | — | Em uso |
| Infraestrutura local | `modules/med-nearby` | Ponte nativa Android para o Nearby Connections | APP #118 | Em uso na R3 |
| Infraestrutura local | `features/exportacao` | Montagem do XML para o REDCap, com escopo conforme o perfil | APP #22, #138 | Em uso na R3 |
| Infraestrutura local | `assets/modelo` | Arquivo `.onnx` do modelo e sua descrição `modelo.json`, colocados no APK pelo plugin de build `plugins/with-modelo-ia.js`. O arquivo não é versionado no repositório | APP #12 | Em uso |

As funcionalidades que dependem do banco seguem o mesmo padrão: a regra de negócio define o tipo do repositório de que precisa, o pacote `db` implementa esse tipo e o arquivo `composition.ts` da funcionalidade liga os dois. As telas importam só a composição, e o lint do aplicativo recusa o import direto de `@/db` nas rotas e nas telas.

### 4.2 Requisitos e restrições de arquitetura

1. Todo o processamento acontece nos tablets, sem servidor, acesso à internet ou dados móveis. A sincronização usa Bluetooth e Wi-Fi para comunicação direta de curto alcance ou troca manual de arquivo cifrado. [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md), [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171).
2. A LGPD é tratada como requisito não funcional, mesmo com o sistema offline ([Ata 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md)).
3. O resultado nunca aparece nas telas do paciente.
4. Depois que o teste começa, o paciente não pode voltar para a área do profissional ([Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md)).
5. O aplicativo salva todas as métricas de traçado que o conjunto de tablet e caneta fornecer: coordenadas, tempo, velocidade (calculada a partir das coordenadas e do tempo) e, quando houver, pressão e inclinação ([Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md)). Esses dados vão para o XML. O modelo usa somente as imagens finais, porque o dataset não tem dados de caneta ([Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)).
6. Apagamentos e desistências são registrados pelo próprio aplicativo, sem anotação manual ([Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md), [Ata 07](../atas-reunioes/Ata-07-EPS-2026-09-23-PO.md)).
7. O progresso da avaliação é salvo no tablet, conforme a onda 2 do [Sequenciador](sequenciador.md).

## 5. Visão de processos

### 5.1 Fluxo da avaliação

O diagrama de atividades segue o fluxo descrito pelo *Product Owner* na [Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md) e inclui o botão de desistência e o registro das instruções definidos na [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md).

**Figura 4:** Diagrama de atividades da avaliação

![Diagrama de atividades com raias para profissional de saúde, aplicativo e paciente](../assets/imagens/arquitetura/diagrama-atividades-med.svg)

**Fonte:** [Daniel Ferreira Nunes](https://github.com/Mach1r0), 2026. [Consultar a fonte PlantUML](../assets/imagens/arquitetura/diagrama-atividades-med.puml).

1. O profissional faz login, inicia a avaliação e informa nome, CPF, número da ficha, data de nascimento, escolaridade e, se quiser, sexo do paciente.
2. O aplicativo bloqueia a área do profissional e exibe o TCLE.
3. Se o termo for recusado, a recusa é registrada e a avaliação é cancelada.
4. Para cada uma das três tarefas, o aplicativo mostra a instrução e o paciente desenha. O paciente pode desfazer o último traço ou limpar a área, e cada apagamento fica registrado.
5. Se o paciente desistir, o aplicativo registra a desistência e a tarefa em que ele parou.
6. Cada desenho confirmado é salvo com a imagem final e o traçado.
7. O paciente vê a tela de encerramento, sem resultado.
8. Se os três desenhos foram confirmados, o aplicativo executa a inferência e salva a classe prevista, as probabilidades, os mapas de calor e a versão do modelo.
9. O profissional volta à sua área, registra se deu instruções durante o teste e quais foram, consulta os desenhos com os mapas de calor e o resultado e, se quiser, gera o XML.

### 5.2 Estados da avaliação

A avaliação passa por estados bem definidos. Guardar o estado no banco permite retomar uma avaliação quando o aplicativo é fechado no meio do teste e contar desistências por tarefa, que é uma das métricas do [Canvas MVP](canvas-mvp.md).

**Figura 5:** Diagrama de estados da avaliação

![Diagrama de estados da avaliação, de aguardando consentimento até concluída, cancelada ou interrompida](../assets/imagens/arquitetura/diagrama-estados-avaliacao.svg)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026.

| Estado | Quando ocorre |
|---|---|
| Aguardando consentimento | O profissional informou os dados do paciente e o TCLE está na tela |
| Em andamento | O TCLE foi aceito e o paciente está fazendo as tarefas |
| Processando resultado | Os três desenhos foram confirmados e a inferência está em execução |
| Erro na inferência | O modelo falhou. A inferência pode ser executada de novo, porque os desenhos já estão salvos |
| Concluída | O resultado foi salvo |
| Cancelada | O TCLE foi recusado |
| Interrompida | O paciente desistiu. A tarefa em que ele parou fica registrada |

### 5.3 Sequência da inferência

O diagrama de sequência detalha o trecho entre a confirmação do último desenho e o registro do resultado. A tela de encerramento aparece antes da inferência terminar, para que o paciente não espere pelo processamento.

**Figura 6:** Diagrama de sequência da inferência

![Diagrama de sequência entre a interface do paciente, a captura, o orquestrador da avaliação, o preparo da imagem, o motor de inferência e a persistência](../assets/imagens/arquitetura/diagrama-sequencia-inferencia.svg)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026.

### 5.4 Sincronização entre tablets

A tela **Sincronizar tablets** fica disponível após o login para médicos e superusuários. A confirmação usa os quatro primeiros dígitos do CPF do profissional autenticado. Cada tablet mantém os próprios registros e incorpora os dados recebidos durante uma troca iniciada pelo profissional.

| Transporte | Fluxo |
|---|---|
| Nearby Connections | Os dois tablets descobrem um ao outro e exibem o mesmo código de conferência de quatro caracteres. Após conferir o código e confirmar o CPF em cada aparelho, os tablets trocam seus vetores de versão e enviam, nos dois sentidos, apenas os registros que faltam ao outro. Cada lote é gravado em uma transação e confirmado antes do próximo. Em caso de interrupção, os lotes gravados ficam no destino e a próxima troca envia os que faltam |
| Arquivo cifrado | O tablet de origem exporta uma cópia dos registros sincronizáveis em pacote cifrado com AES-GCM. O profissional seleciona o arquivo no destino e informa o código de transferência de 12 caracteres gerado na origem. O destino aplica os registros em lotes. Cada operação de exportação ou importação exige a confirmação do profissional. Para trocar dados nos dois sentidos, é preciso gerar e importar um pacote em cada direção |

A troca inclui contas profissionais, pacientes e avaliações `concluida`, `interrompida` e `cancelada`. Cada avaliação leva os dados associados disponíveis, como TCLE, tarefas, desenhos, traçados, desistência, resultado da inferência e histórico de marcação. Avaliações aguardando consentimento, em andamento, em processamento ou com erro na inferência ficam no tablet de origem até alcançar um estado sincronizável.

Os dois transportes usam as mesmas [regras de conciliação](#86-dados-da-sincronizacao-e-do-superusuario). O CPF circula no canal protegido do Nearby ou no pacote cifrado. O destino cifra o campo novamente e gera o índice de busca com sua própria chave. O arquivo SQLite e as chaves locais ficam em cada tablet.

A saída de dados de atendimento do aparelho é uma exceção à regra geral do projeto de que nenhum dado de atendimento, imagem, traçado ou resultado sai do tablet. A exceção foi decidida na [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md) e se limita à troca direta entre tablets da mesma pesquisa, iniciada e confirmada pelo profissional. Não há servidor, serviço remoto nem envio pela internet, e o APK não tem permissão de internet. [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171).

### 5.5 Acesso e administração do superusuário

Em um tablet sem superusuário, a opção **Configurar administrador** no login permite cadastrar o primeiro responsável pela pesquisa. O aplicativo gera uma senha provisória, mostra-a uma vez e exige a troca antes de liberar a tela inicial. Para preparar outro tablet da mesma coleta, o manual orienta entrar com uma conta de médico e receber o administrador já cadastrado por sincronização. [Manual de instalação](manual-instalacao.md), [APP PR #170](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/170).

O cadastro comum cria um médico. O perfil da sessão controla a visibilidade da área administrativa e seu acesso direto em `/superusuario` e `/novo-superusuario`. Os repositórios também verificam se o solicitante é um superusuário ativo antes de executar as operações administrativas, e as consultas de exames respeitam o perfil de quem está autenticado. [APP PR #129](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/129), [APP PR #131](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/131), [APP PR #164](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/164).

| Perfil | Consultas e ações |
|---|---|
| Médico | Consulta e exporta os próprios exames |
| Superusuário | Consulta os exames de todos os profissionais disponíveis no banco local e pode exportar a coleta inteira em XML. Na área administrativa, lista contas, redefine a senha de médicos ativos, desativa seus acessos preservando os exames e cadastra outros superusuários |

O perfil de superusuário e a referência a quem o concedeu são replicados com o cadastro. O acesso dos demais profissionais continua vinculado à autoria dos exames, inclusive quando os registros vieram de outro tablet. [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md), [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171), [APP #138](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/138).

## 6. Visão de implementação

### 6.1 Tecnologias

A tecnologia definida a princípio pela equipe é:

| Parte | Tecnologia | Onde roda |
|---|---|---|
| Aplicativo (telas e lógica) | Expo (React Native) | Tablet |
| Banco de dados | SQLite com SQLCipher, acessado pelo `expo-sqlite` | Tablet |
| Sincronização por proximidade | Google Nearby Connections, acessado pelo módulo Expo nativo `med-nearby` | Tablets Android próximos |
| Modelo de IA (treino e exportação) | PyTorch, com Python | Máquina de desenvolvimento |
| Modelo de IA (execução) | ONNX Runtime (`onnxruntime-react-native`), somente na CPU ([APP PR #157](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/157)) | Tablet |

Não existe backend separado. O Python é usado apenas no repositório de IA, para tratar o dataset, treinar, avaliar e exportar o modelo. No tablet, o modelo exportado é executado pelo próprio aplicativo, sem servidor local nem chamada de rede. Isso segue o que foi discutido na [Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md): uma API rodando dentro do tablet não traria ganho que justificasse a complexidade.

### 6.2 Repositórios e pacotes

| Repositório | Responsabilidade |
|---|---|
| `2026.2-UNB-FCTE_UNIEURO_MED-APP` | Aplicativo Expo: telas, avaliação, captura, banco SQLite, inferência, exportação, sincronização e gestão de contas |
| `2026.2-UNB-FCTE_UNIEURO_MED-IA` | Tratamento do dataset, treino, avaliação e exportação do modelo com Python e PyTorch |
| `2026.2-UNB-FCTE_UNIEURO_MED-DOCS` | Documentação do produto e do processo, site MkDocs e dashboard |

O projeto Expo do aplicativo está em `aplicativo/projeto-unieuro/`, dentro do `MED-APP`. A organização em pacotes e camadas está na [seção 4.1](#41-pacotes-e-funcionalidades). A árvore abaixo mostra os principais caminhos da branch `develop` em 01/12/2026, ao fim da R3.

```text
MED-APP
└── aplicativo/projeto-unieuro          # projeto Expo
    ├── src
    │   ├── app                         # rotas (Expo Router): login, exame, resultado, sincronização e administração
    │   ├── features                    # um pacote por funcionalidade
    │   │   ├── auth                    # cadastro, login, sessão e recuperação de senha
    │   │   ├── avaliacao               # atendimento, TCLE, fluxo da avaliação e marcação
    │   │   ├── home                    # tela inicial e consultas pelo perfil
    │   │   ├── settings                # conta do profissional
    │   │   ├── acessibilidade          # ajustes de exibição do teste
    │   │   ├── captura                 # traçado e imagem de cada desenho
    │   │   ├── inferencia              # preparo dos desenhos e execução do modelo (ONNX Runtime)
    │   │   ├── resultado               # resultado e mapas para o profissional
    │   │   ├── exportacao              # XML para o REDCap
    │   │   ├── sincronizacao           # Nearby, arquivo cifrado e conciliação
    │   │   ├── superusuario            # administrador inicial e gestão de contas
    │   │   └── shared                  # CPF, nome e busca
    │   ├── db                          # migrações, repositórios, cifra e sincronização (sync-repository.ts)
    │   ├── hooks                       # hooks compartilhados
    │   └── constants                   # tema e constantes
    ├── modules/med-nearby              # módulo Expo nativo do Nearby Connections
    ├── plugins/with-modelo-ia.js       # coloca o modelo em assets/modelo no build
    └── assets
        └── images

MED-IA
├── dados
├── treinamento
├── avaliacao
└── exportacao
```

As rotas em `src/app` formam a camada de apresentação e só dependem dos pacotes de `src/features`. Os pacotes de negócio ficam em `src/features`, um por funcionalidade, e a persistência fica em `src/db`. O `tsconfig.json` declara o alias `@/` apontando para `src`, então os imports entre pacotes usam esse prefixo. O pacote `assets/modelo` recebe o arquivo gerado por `exportacao` no MED-IA. Essa é a única ligação entre os dois repositórios.

Na R3, a rota `src/app/sincronizar.tsx` usa o serviço de `src/features/sincronizacao`, que acessa os registros por `src/db/sync-repository.ts` e delega a comunicação de proximidade ao módulo `modules/med-nearby`. As rotas `src/app/superusuario.tsx` e `src/app/novo-superusuario.tsx` usam `src/features/superusuario`, que se conecta ao repositório de profissionais para a gestão de contas.

### 6.3 Contrato entre aplicativo e modelo

O modelo recebe as três imagens (relógio, cópia do cubo e teste de trilhas, as tarefas confirmadas na [Ata 09](../atas-reunioes/Ata-09-EPS-2026-10-05-PO.md)) e devolve:

- a probabilidade de cada classe (normal, CCL e demência);
- a classe prevista, por exemplo "0,91 → CCL";
- três mapas de calor, um por desenho, mostrando os traços que mais influenciaram a decisão.

O modelo não gera um escore numérico como os testes em papel. Estão em estudo duas estratégias: três CNNs com mecanismo de atenção, como no artigo do dataset, ou as três imagens em escala de cinza combinadas como canais de uma única imagem ([Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)). A estratégia escolhida muda o pré-processamento, então o contrato abaixo deve ser versionado junto com o modelo:

- ordem das três imagens na entrada;
- dimensões, número de canais e normalização;
- formato do arquivo exportado e runtime usado no aplicativo;
- ordem das classes na saída e formato dos mapas de calor;
- versão do modelo, que é gravada junto com cada inferência.

O contrato implementado no aplicativo ([APP PR #157](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/157)) segue o documento `docs/exportacao-do-modelo.md` do `MED-IA`. Cada desenho entra em RGB de 256 × 256 pixels, com os canais separados e cada pixel dividido por 255; a normalização fica dentro do modelo. Antes disso, os traços válidos, sem os desfeitos nem os apagados, são recortados pela caixa dos pontos e ajustados à caixa usada no treino. O arquivo `.onnx` devolve a probabilidade de CCL do exame inteiro, a contribuição de cada desenho na escala do logit e um mapa de 8 × 8 células por desenho, calculado por oclusão. Essa saída difere da classificação em três classes descrita nas seções anteriores (ver [Pendências](#10-pendencias)).

## 7. Visão de implantação

Em produção, cada tablet é um nó de execução independente e guarda seu próprio banco. O diagrama mostra a instalação em um tablet, repetida nos demais. Quando dois tablets próximos são sincronizados, os APKs se comunicam diretamente. A máquina de desenvolvimento é onde o modelo é treinado e exportado antes de entrar no APK.

**Figura 7:** Diagrama de implantação

![Diagrama de implantação com a máquina de desenvolvimento, o tablet Android, a caneta e o REDCap](../assets/imagens/arquitetura/diagrama-implantacao.svg)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026, adaptado do diagrama original de [Daniel Ferreira Nunes](https://github.com/Mach1r0).

- O modelo é treinado com Python e PyTorch, exportado e incluído no APK durante o build do projeto Expo.
- O APK é instalado manualmente nos tablets, sem publicação em loja ([Lean Inception](lean-inception.md#2-e-nao-e-faz-nao-faz)).
- O banco SQLite, as imagens e os traçados ficam no armazenamento privado do aplicativo, que outros aplicativos não conseguem ler.
- O arquivo do banco é cifrado por inteiro com SQLCipher. A chave tem 256 bits, é gerada aleatoriamente no primeiro uso e fica no cofre do Android (Keystore, pelo `expo-secure-store`), fora do SQLite. Quem copiar só o arquivo do banco, por exemplo por acesso direto ao sistema de arquivos do tablet (ADB com root) ou por extração física do armazenamento, não consegue abri-lo ([APP #17](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/17)).
- O XML precisa ser gravado em uma pasta escolhida pelo profissional. Se ficasse no armazenamento privado, não seria possível copiá-lo para o REDCap.
- A inferência roda no tablet, sem chamadas de rede.
- O APK de entrega bloqueia a permissão de internet. Para a troca por proximidade, o módulo nativo solicita as permissões de Bluetooth, Wi-Fi e localização exigidas pela versão do Android ao iniciar a sincronização. A conexão por proximidade requer o APK com o módulo nativo. [APP #63](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/63), [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171).
- O backup automático e a migração de dados do Android ficam desligados. A troca de registros entre tablets usa a sincronização do aplicativo. [APP #62](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/62).

## 8. Modelagem de dados

Esta seção descreve os dados que o aplicativo guarda no banco SQLite do tablet, em três níveis: o modelo conceitual (MER), o diagrama entidade-relacionamento (DER) e o esquema lógico, com as tabelas, as colunas e as chaves. Os campos de cadastro são os definidos pelo cliente na [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md), com o CPF do paciente pedido pelo *Product Owner* na [Ata 09](../atas-reunioes/Ata-09-EPS-2026-10-05-PO.md). Os dados de traçado, inferência, horário, profissional e paciente são os pedidos para o XML na [Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md).

### 8.1 Modelo Entidade-Relacionamento (MER)

**Entidades e atributos**

Os identificadores estão sublinhados, e os atributos opcionais estão marcados com (opcional).

| Entidade | Atributos |
|---|---|
| PROFISSIONAL | <u>id_profissional</u>, nome_completo, email, crm, cpf, senha_hash, perfil, concessor do perfil (opcional), senha provisória, situação da conta |
| PACIENTE | <u>id_paciente</u>, nome, cpf, numero_ficha, data_nascimento, escolaridade_anos, sexo (opcional) |
| AVALIACAO | <u>id_avaliacao</u>, data_hora_inicio, data_hora_termino (opcional), estado, instrucoes_dadas (opcional), tarefa_interrompida (opcional) |
| CONSENTIMENTO | <u>id_consentimento</u>, versao_tcle, aceito, assinado_por, data_hora |
| TAREFA | <u>id_tarefa</u>, tipo, ordem, data_hora_inicio, data_hora_termino (opcional) |
| DESENHO | <u>id_desenho</u>, imagem_final, data_hora_confirmacao |
| EVENTO_TRACADO | <u>id_evento</u>, tipo, ordem, ponteiro (opcional), coord_x (opcional), coord_y (opcional), instante, pressao (opcional), inclinacao_x (opcional), inclinacao_y (opcional) |
| INFERENCIA | <u>id_inferencia</u>, classe_prevista, prob_normal, prob_ccl, prob_demencia, versao_modelo, data_hora |
| MAPA_CALOR | <u>id_mapa</u>, imagem |
| EXPORTACAO | <u>id_exportacao</u>, data_hora, versao_esquema_xml, nome_arquivo |

**Relacionamentos**

| Relacionamento | Entidades | Cardinalidade | Descrição |
|---|---|---|---|
| CONDUZ | PROFISSIONAL e AVALIACAO | 1:N | Um profissional conduz várias avaliações, e cada avaliação é conduzida por um único profissional |
| CONCEDE PERFIL | PROFISSIONAL e PROFISSIONAL | 1:N | Um superusuário pode cadastrar outros superusuários. O administrador inicial não tem concessor |
| PARTICIPA | PACIENTE e AVALIACAO | 1:N | Um paciente pode participar de várias avaliações, e cada avaliação é de um único paciente |
| REGISTRA | AVALIACAO e CONSENTIMENTO | 1:1 | Cada avaliação tem no máximo um registro de consentimento. Ele não existe enquanto o TCLE está na tela |
| POSSUI | AVALIACAO e TAREFA | 1:N | Uma avaliação tem até três tarefas. Uma avaliação interrompida pode ter menos |
| RESULTA_EM | TAREFA e DESENHO | 1:1 | Cada tarefa tem no máximo um desenho confirmado |
| CAPTURA | TAREFA e EVENTO_TRACADO | 1:N | Cada tarefa registra vários eventos de traçado (início de traço, ponto, desfazer ou limpar), mesmo que o desenho não seja confirmado |
| GERA | AVALIACAO e INFERENCIA | 1:1 | Uma avaliação tem no máximo uma inferência, que só existe quando os três desenhos foram confirmados |
| PRODUZ | INFERENCIA e MAPA_CALOR | 1:N | Cada inferência produz três mapas de calor |
| REFERE_SE | DESENHO e MAPA_CALOR | 1:1 | Cada mapa de calor se refere a um desenho |
| SOLICITA | PROFISSIONAL e EXPORTACAO | 1:N | Um profissional pode solicitar várias exportações |
| EXPORTA | AVALIACAO e EXPORTACAO | N:N | Uma avaliação pode ser exportada mais de uma vez, e uma exportação reúne uma ou mais avaliações, como no botão "Exportar todos" da tela inicial |

Duas regras não aparecem no diagrama, porque a notação só permite cardinalidade máxima 1 ou N: uma avaliação tem no máximo **três** tarefas, e cada inferência tem exatamente **três** mapas de calor. O aplicativo precisa garantir essas regras.

### 8.2 Diagrama Entidade-Relacionamento (DER)

**Figura 8:** Diagrama Entidade-Relacionamento do MVP. Os campos de perfil e sincronização da R3 estão na [seção 8.6](#86-dados-da-sincronizacao-e-do-superusuario)

![Diagrama entidade-relacionamento com as entidades profissional, paciente, avaliação, consentimento, tarefa, desenho, evento de traçado, inferência, mapa de calor e exportação, seus atributos e as cardinalidades dos relacionamentos](../assets/imagens/arquitetura/der-med.png)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026.

### 8.3 Esquema lógico do banco

O esquema lógico traduz o DER nas tabelas do SQLite. Cada entidade vira uma tabela com chave primária `id`, cada relacionamento 1:N vira uma chave estrangeira na tabela do lado N, cada relacionamento 1:1 vira uma chave estrangeira com valor único, e o relacionamento N:N entre avaliação e exportação vira a tabela `exportacao_avaliacao`. Na figura, cada ligação vai da tabela referenciada para a tabela com a chave estrangeira, com a cardinalidade de cada lado. A figura mostra o modelo planejado em 10/10/2026. A tabela logo abaixo dela registra as tabelas que existem no código, com a versão do esquema em que cada uma foi criada.

**Figura 9:** Esquema lógico do banco SQLite do MVP. A [seção 8.6](#86-dados-da-sincronizacao-e-do-superusuario) complementa o esquema com as migrações de perfil e sincronização

![Modelo lógico com as tabelas profissional, avaliacao, paciente, consentimento, exportacao, tarefa, inferencia, mapa_calor, exportacao_avaliacao, evento_tracado e desenho, com colunas, tipos, chaves primárias, chaves estrangeiras, valores únicos e a cardinalidade de cada ligação](../assets/imagens/arquitetura/esquema-logico-banco.png)

**Fonte:** [Gabriel Lopes de Amorim](https://github.com/BrzGab), 2026.

**Tabelas que já existem no código**

| Tabela | Migração | Origem | O que guarda |
|---|---|---|---|
| `profissional` | Versões 1 e 2 | APP #5, #6 e #42 | Cadastro do profissional. O CPF é guardado como `cpf_cifrado` (AES-GCM) e `cpf_indice` (HMAC-SHA256, único), com a chave no Keystore do Android |
| `paciente` | Versão 3 | APP #7 | Os seis dados do paciente. O CPF segue o mesmo formato do profissional, e o índice único permite reconhecer o paciente que volta. O sexo pode ficar vazio |
| `avaliacao` | Versão 3 | APP #7 | O atendimento: médico, paciente, data e hora de início e estado. Nasce em `aguardando_consentimento`, e o `CHECK` já aceita os sete estados da [seção 5.2](#52-estados-da-avaliacao) |
| `consentimento` | Versões 5, 7 e 8 | — | Aceite ou recusa do TCLE, autorizações de uso dos dados e CPF cifrado do responsável legal |
| `tarefa`, `desenho` e `evento_tracado` | Versão 6 | APP #10, #23 | Tarefas do exame, imagem final de cada desenho e eventos do traçado |
| `exclusao` | Versão 11 | APP #47, #58 | Pedidos de exclusão. Sem uso desde a [Ata 13](../atas-reunioes/Ata-13-EPS-2026-11-16-PO.md): o código da exclusão saiu do aplicativo, mas a tabela, as colunas `excluido_em` e `excluido_por` e os gatilhos continuam no banco, porque migração publicada não é editada |
| `marcacao` | Versão 12 | Ata 13 | Histórico de marcação do exame como teste ou ensino, que substituiu a exclusão |
| `resultado_modelo` | Versão 13 | APP #12 | Resultado do modelo de cada exame: probabilidade, contribuição e mapa de cada desenho, versão do modelo, duração e data. Não aceita alteração nem remoção |
| `dispositivo`, `sync_*` e `*_alias` | Versão 15 | APP #118 | Dados da sincronização, descritos na [seção 8.6](#86-dados-da-sincronizacao-e-do-superusuario) |

**Convenções**

- As versões do esquema ficam na lista `MIGRATIONS` de `src/db/schema.ts`, e a versão atual do banco fica no `PRAGMA user_version`. Uma migração publicada nunca é editada: cada mudança é um passo novo no fim da lista, porque os tablets que já criaram o banco não executam os passos anteriores de novo.
- Datas e horários são `TEXT` no formato ISO 8601. Valores lógicos são `INTEGER`, com 0 ou 1. Imagens são `BLOB`.
- As chaves estrangeiras são ligadas por `PRAGMA foreign_keys = ON`, e as restrições de cada coluna (formato do índice do CPF, data de nascimento, escolaridade não negativa, valores aceitos do sexo e do estado) ficam em `CHECK` no próprio banco.
- O CPF do profissional e o do paciente passam pelo mesmo protetor (`cpfProtector`). A cifra e o índice de busca são específicos do tablet que os gerou. Durante a importação, o tablet de destino gera ambos com sua própria chave.
- O arquivo do banco inteiro é cifrado com SQLCipher, o que protege também o nome, a data de nascimento, os desenhos, os traçados e os resultados. A chave do banco é aleatória, não deriva de senha de pessoa e nunca é gravada no SQLite. O aplicativo confere que o SQLCipher está presente antes de aplicar a chave, para não gravar em texto claro num build sem ele (como o Expo Go). Se já existe banco e a chave sumiu do cofre, o aplicativo não cria outra: avisa que é preciso procurar o suporte, porque uma chave nova deixaria o banco ilegível de vez. Um banco gravado em texto claro, de uma versão anterior ao SQLCipher, não é migrado: o aplicativo reconhece o cabeçalho `SQLite format 3` do arquivo, não abre o banco e orienta reinstalar o aplicativo, o que apaga os dados locais. A decisão é aceitável porque o aplicativo ainda não está em uso em produção e só tem dados de teste.
- O CPF continua cifrado também no campo, com o índice de busca, porque a busca e a recusa de CPF repetido dependem dele. A chave do banco é de cada tablet e não faz parte do que a sincronização troca.
- O `dados/schema.sql` do MED-IA reproduzia a versão 1. O aplicativo é a fonte do esquema usado nos tablets.

### 8.4 Evento de traçado

A entidade EVENTO_TRACADO segue o formato usado na prova de conceito da captura ([APP #60](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/60)), ajustado na [DOCS #89](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-DOCS/issues/89):

| Tipo | Quando é registrado | Campos preenchidos |
|---|---|---|
| `inicio` | Primeiro ponto de cada traço | ponteiro, coordenadas, instante e, se a caneta informar, pressão e inclinação |
| `ponto` | Cada ponto seguinte do mesmo traço | Os mesmos do `inicio` |
| `desfazer` | O paciente desfaz o último traço | Só ordem e instante |
| `limpar` | O paciente apaga tudo | Só ordem e instante |

- O instante é contado em milissegundos desde o início da tarefa, e a ordem é única dentro da tarefa.
- A caneta informa a inclinação em dois eixos, por isso o modelo guarda `inclinacao_x` e `inclinacao_y`. O ponteiro diz se o traço veio da caneta, do dedo ou do mouse.
- Todos os eventos ficam gravados, inclusive os traços desfeitos e as áreas limpas, e o desenho que vale é reconstruído a partir deles. Essa é a decisão do cliente nas [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md) e [Ata 07](../atas-reunioes/Ata-07-EPS-2026-09-23-PO.md): o paciente pode apagar, mas a tentativa de apagar ou recomeçar fica registrada como dado da coleta. O critério da APP #23 que fala em remover o traço "dos dados capturados" precisa ser alinhado a essa decisão.

### 8.5 Integração entre o modelo de IA e o banco

O modelo de IA não acessa o banco por conta própria, e o arquivo do banco não sai do tablet. Os registros só saem do aparelho pela sincronização entre tablets, autorizada pelo profissional e descrita na [seção 5.4](#54-sincronizacao-entre-tablets). O repositório MED-IA só trata o conjunto de dados, treina e exporta o arquivo do modelo, que entra no APK em `assets/modelo`. No tablet, quem lê e grava o banco é o aplicativo:

1. Ao confirmar cada desenho, a captura grava em `desenho` a imagem final e, em `evento_tracado`, todos os eventos daquela tarefa.
2. Quando os três desenhos estão confirmados, o orquestrador muda a avaliação para `processando_resultado`.
3. O pacote de inferência lê as três imagens da avaliação, na ordem do contrato da [seção 6.3](#63-contrato-entre-aplicativo-e-modelo), prepara a entrada e executa o modelo embarcado.
4. O resultado é gravado em `resultado_modelo`, com a probabilidade, a contribuição e o mapa de cada desenho, a versão do modelo e a duração, na mesma transação que leva a avaliação a `concluida`. As tabelas `inferencia` e `mapa_calor` do modelo planejado foram reunidas nessa tabela. Se o modelo falhar, a avaliação passa a `erro_inferencia` e pode ser processada de novo, porque os desenhos continuam gravados.
5. O resultado só é lido pelas telas do profissional e pelo exportador XML.

Os dados de caneta ficam em `evento_tracado` para o XML e para a pesquisa, mas não entram no modelo, porque o conjunto de dados de treino não tem dados de caneta ([Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md)).

### 8.6 Dados da sincronização e do superusuário

A migração 9 grava `perfil` (`medico` ou `superusuario`) e `superusuario_por` em `profissional`. A migração 14 acrescenta `senha_provisoria`. O banco armazena hashes de senha. A migração 15 acrescenta `uuid`, `versao_hlc`, `origem_id` e `origem_seq` aos registros de `profissional`, `paciente` e `avaliacao`. Ela também cria a exclusão lógica usada pela sincronização, com as colunas `ativo` e `exclusao` em `paciente` e `avaliacao`, e a coluna `recebimento_pendente` em `avaliacao`, que vale 1 apenas enquanto a sincronização grava uma avaliação recebida e as tabelas ligadas a ela, como o resultado do modelo vindo do outro tablet. Essa exclusão lógica é diferente da exclusão de exame da versão 11, que não é mais usada. O `id` inteiro continua atendendo aos relacionamentos no banco local. O UUID identifica registros entre tablets, inclusive o profissional que concedeu o perfil.

| Estrutura | Responsabilidade |
|---|---|
| `dispositivo` e `sync_contador` | Identificam os tablets e mantêm o contador e o relógio lógico híbrido (HLC) locais |
| `sync_vetor` | Indica até qual sequência de cada origem o tablet já recebeu dados |
| `profissional_alias` e `paciente_alias` | Associam UUIDs a um cadastro local quando registros dos dois tablets representam a mesma pessoa |
| `sync_log` e `sync_conflito` | Registram as trocas e os conflitos sem guardar CPF, hash de senha ou dados que identifiquem o paciente |

Em atualizações concorrentes conciliáveis, prevalece a versão mais recente pelo HLC, que combina tempo e contador lógico. A desativação de uma conta e a concessão do perfil de superusuário são preservadas mesmo quando a outra cópia tem uma versão mais nova. A exclusão lógica também prevalece, para que um registro removido não reapareça após a troca. Essas exceções foram decididas pela equipe na implementação e complementam a regra da [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md), que fala apenas em prevalecer a alteração mais recente. Sem elas, uma troca de senha feita em outro tablet, por ser mais recente, reativaria uma conta desativada. As exceções precisam ser validadas com o *Product Owner* (ver [Pendências](#10-pendencias)).

Pacientes com o mesmo CPF são unificados e preservam a ficha já usada no destino. Um paciente novo recebe outra ficha se o número trazido da origem já estiver em uso. A unificação de profissionais exige correspondência de CPF e CRM com UF, sem conflito de identidade. Registros incompatíveis ficam em quarentena para análise. O conteúdo clínico de uma avaliação já finalizada é preservado na conciliação. A sincronização atualiza sua marcação e aplica exclusões lógicas. [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171).

## 9. Decisões arquiteturais

| Decisão | Justificativa | Origem |
|---|---|---|
| Estilo monólito modular em camadas | Um único aplicativo offline, com módulos separados por responsabilidade e cada camada dependendo só das camadas abaixo dela | Definição da equipe, [seção 3](#3-estilo-arquitetural) |
| Execução 100% local no tablet, sem backend | Custo de infraestrutura que ninguém assumiria e proteção dos dados do paciente | [Ata 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md), [Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md) |
| Aplicativo em Expo (React Native), distribuído como APK | Tablets da UniEuro e escopo sem Web, iOS ou loja | Definição da equipe, [Lean Inception](lean-inception.md) |
| Banco SQLite no tablet | Banco relacional em arquivo, sem servidor, proposto na Ata 02 | [Ata 02](../atas-reunioes/Ata-02-EPS-2026-08-24-PO.md) |
| CPF cifrado no campo, com índice de busca | Mantém a recusa de CPF repetido e a recuperação do CPF para a sincronização, sem deixá-lo legível no arquivo do banco | [APP #42](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/42) |
| Paciente reconhecido pelo CPF | O *Product Owner* pediu o CPF para diferenciar homônimos, e o paciente que volta é reaproveitado em vez de cadastrado de novo | [Ata 09](../atas-reunioes/Ata-09-EPS-2026-10-05-PO.md), [APP #7](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/7) |
| Esquema do banco mantido no aplicativo | O Expo não executa o script Python do MED-IA, e o modelo de IA não acessa o banco | [Seção 8.3](#83-esquema-logico-do-banco) |
| Modelo treinado em PyTorch e executado no aparelho | Realiza a inferência no tablet sem enviar dados a um serviço externo | [Visão do Produto](visao.md) |
| Modelo exportado em ONNX e executado pelo ONNX Runtime, somente na CPU | O tablet comum não garante aceleração, e o resultado precisa ser o mesmo em qualquer aparelho | [APP PR #157](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/157) |
| Saída do modelo com classe, probabilidades e mapas de calor | O profissional precisa ver o desenho, o motivo da decisão e a margem de erro para confiar no resultado | [Lean Inception](lean-inception.md#4-personas) |
| Resultado visível somente para o profissional | Não constranger o paciente | [Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md) |
| Exportação em XML por ação do profissional | Importação no REDCap pela equipe de pesquisa | [Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md) |
| Salvar todas as métricas de caneta disponíveis | Os dados alimentam a pesquisa mesmo sem entrar no modelo | [Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md) |
| Registro automático de apagamentos e desistências | Métricas do Canvas MVP sem anotação manual. O cliente pediu que a tentativa de apagar ou recomeçar fique registrada como dado da coleta | [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md), [Ata 07](../atas-reunioes/Ata-07-EPS-2026-09-23-PO.md) |
| APK de entrega sem permissão de internet | Restringe o aplicativo à execução local e à comunicação de proximidade autorizada pelo profissional | [APP #63](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/63), [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171) |
| Backup e migração de dados do Android desligados | Evita a cópia automática do banco local pelo sistema operacional | [APP #62](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/62) |
| Sincronização direta com alternativa por arquivo cifrado | Permite compartilhar os registros da pesquisa entre tablets sem servidor, inclusive quando o Nearby estiver indisponível | [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md), [APP PR #171](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/pull/171) |
| Superusuário como perfil da conta profissional | Permite ao responsável administrar contas e consultar a coleta reunida no tablet. O perfil acompanha o cadastro na sincronização | [Ata 12](../atas-reunioes/Ata-12-EPS-2026-11-09-PO.md), [APP #119](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/119) |
| Banco inteiro cifrado com SQLCipher, com chave aleatória no Keystore do Android | O CPF cifrado no campo não protegia o nome, a data de nascimento, os desenhos nem os resultados. Cifrar o arquivo inteiro protege todos eles, e a chave fora do banco impede que a cópia do arquivo seja aberta | [APP #17](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/17) |

## 10. Pendências

| Item | Situação |
|---|---|
| Saída do modelo | O modelo em uso devolve a probabilidade de CCL, e não três classes. As seções [1.1](#11-finalidade), [4](#4-visao-logica) e [5.1](#51-fluxo-da-avaliacao), a tabela de decisões e a [Visão do Produto](visao.md) ainda falam em normal, CCL e demência e precisam ser alinhadas à [seção 6.3](#63-contrato-entre-aplicativo-e-modelo) |
| Páginas com a figura antiga das tarefas | A [Ata 09](../atas-reunioes/Ata-09-EPS-2026-10-05-PO.md) confirmou relógio, cubo e trilhas. A página de [Funcionalidades](funcionalidades.md) ainda fala em pentágono e precisa ser alinhada |
| Termo "escore" nas outras páginas | A [Visão do Produto](visao.md), a [Lean Inception](lean-inception.md) e as [Funcionalidades](funcionalidades.md) falam em escore por tarefa e escore geral. O modelo devolve classe, probabilidades e mapas de calor, então essas páginas precisam ser alinhadas |
| Faixa de incerteza | A probabilidade de cada classe pode cumprir esse papel, como o *Product Owner* sugeriu na [Ata 03](../atas-reunioes/Ata-03-EPS-2026-08-31-PO.md). Confirmar |
| Mapas de calor no MVP | Na [Ata 04](../atas-reunioes/Ata-04-EPS-2026-09-11-PO.md) o mapa de calor foi tratado como adicional pós-MVP. Com a saída atual do modelo, ele passa a fazer parte do resultado. Registrar essa mudança no sequenciador |
| Anonimização do XML | Confirmar quais dados precisam ser anonimizados antes da importação no REDCap |
| Recuperação de senha | Implementada sem e-mail nem rede, com confirmação da identidade pelo CPF e pelo CRM com UF ([APP #48](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/issues/48)). O superusuário também redefine senhas de médicos. Falta o aceite do *Product Owner* sobre os dados de confirmação e o bloqueio após 5 tentativas erradas por 15 minutos |
| Exceções da conciliação | Validar com o *Product Owner* que a desativação de conta, a concessão de superusuário e a exclusão lógica prevalecem sobre a alteração mais recente ([seção 8.6](#86-dados-da-sincronizacao-e-do-superusuario)) |
| Critério da APP #23 | A história diz que o traço desfeito sai "da tela e dos dados capturados". Alinhar à decisão das [Ata 06](../atas-reunioes/Ata-06-EPS-2026-09-15-PO.md) e [Ata 07](../atas-reunioes/Ata-07-EPS-2026-09-23-PO.md): o traço sai da tela, e o desfazer fica registrado |

## 11. Riscos e mitigações

| Risco | Mitigação |
|---|---|
| O modelo escolhido não roda no tablet com desempenho aceitável | Testar a exportação e a execução no aparelho logo nas primeiras sprints do MED-IA |
| O runtime do modelo exigir módulo nativo, que não funciona no Expo Go | Usar *development build* do Expo desde o início do projeto |
| Os mapas de calor dependerem de cálculo de gradiente, que o runtime do celular pode não suportar | Exportar o modelo já devolvendo os mapas como saída, e testar isso cedo |
| O aplicativo e o modelo usarem pré-processamentos diferentes | Manter o contrato da [seção 6.3](#63-contrato-entre-aplicativo-e-modelo) versionado junto com o modelo |
| Perda de dados se o tablet quebrar ou for perdido, ou se o aplicativo for desinstalado ou tiver os dados apagados | Sincronizar periodicamente os registros elegíveis e manter a exportação em XML para o REDCap. Avaliações ainda em andamento ficam no tablet de origem |
| O paciente acessar dados de outros pacientes | Bloquear a área do profissional durante o teste e exigir autenticação para voltar |
| Chave do banco ausente ou ilegível no cofre do Android (Keystore) enquanto o arquivo do banco continua no tablet | O aplicativo preserva o banco existente e orienta procurar o suporte. As cópias disponíveis ficam limitadas aos registros já sincronizados ou exportados |
| Interrupção da troca por proximidade ou conflito de identidade entre cadastros | Preservar lotes gravados e retomar a troca a partir do vetor de versão. Registrar incompatibilidades para análise |
| A caneta não fornecer pressão ou inclinação | Tratar esses campos como opcionais no banco e no XML |

## Histórico de versões

| Versão | Descrição | Autor | Data | Revisor | Data de revisão |
|---|---|---|---|---|---|
| 1.0 | Criação do documento de arquitetura | [Daniel Ferreira Nunes](https://github.com/Mach1r0) | 22/09/2026 | A definir | — |
| 1.1 | Inclusão dos diagramas de atividades e de implantação | [Daniel Ferreira Nunes](https://github.com/Mach1r0) | 22/09/2026 | A definir | — |
| 1.2 | Reorganização do documento nas visões arquiteturais | [Daniel Ferreira Nunes](https://github.com/Mach1r0) | 22/09/2026 | A definir | — |
| 1.3 | Revisão de consistência com as atas e a Visão do Produto, retirada do nome MED como nome do produto e inclusão de introdução, pendências e riscos | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | 23/09/2026 | A definir | — |
| 1.4 | Ajuste dos diagramas de contexto, componentes e atividades, substituição do diagrama de implantação e inclusão dos diagramas de estados, sequência, pacotes e dados | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | 23/09/2026 | A definir | — |
| 1.5 | Registro da tecnologia (Expo, SQLite e PyTorch, sem backend) e da saída do modelo (classe, probabilidades e mapas de calor) | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | 23/09/2026 | A definir | — |
| 1.6 | Alinhamento da seção de repositórios e pacotes à estrutura real do projeto Expo | [Thales Germano](https://github.com/thalesgvl) | 25/09/2026 | A definir | — |
| 1.7 | Inclusão da modelagem de dados (MER e DER) e ajuste das fontes das figuras | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | 26/09/2026 | A definir | — |
| 1.8 | Registro das decisões sobre permissões, backup e transferência de dados do APK | [Gustavo Henrique](https://github.com/GustavoHenriqueRS) | 08/10/2026 | A definir | — |
| 1.9 | Diagrama de pacotes na visão lógica, com as funcionalidades de cada pacote; esquema lógico do banco; evento de traçado, com a decisão de registrar os traços apagados (Atas 06 e 07); integração entre o modelo de IA e o banco; DER com o CPF, a escolaridade e o sexo do paciente | [Gabriel Lopes de Amorim](https://github.com/BrzGab) | 10/10/2026 | A definir | — |
| 1.10 | Registro da decisão de cifrar o banco inteiro com SQLCipher e da guarda da chave no Keystore (APP #17), com o risco de perda da chave e o tratamento do banco legado em texto claro; retirada da pendência sobre proteger os demais dados do paciente | [Cláudio Henrique dos Santos Carvalho](https://github.com/claudiohsc) | 13/11/2026 | A definir | — |
| 1.11 | Documentação da sincronização entre tablets e do perfil de superusuário na R3; atualização dos pacotes, da árvore do repositório, do runtime e do contrato do modelo, das tabelas existentes no banco e das pendências conforme a branch `develop` do MED-APP | [Daniel Ferreira Nunes](https://github.com/Mach1r0) | 06/12/2026 | A definir | — |
