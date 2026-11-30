# Manual de instalação do MNEMA

## 1. Para quem é este manual

Este manual explica como instalar e começar a usar o MNEMA, o aplicativo de rastreio
cognitivo por testes de desenho. Ele é para o **médico** que vai aplicar os exames e para
**quem prepara o tablet** antes do uso.

Você vai precisar de:

- um **tablet Android**;
- o **arquivo do aplicativo**, que termina em `.apk` (a seção 2 explica onde baixar);
- um **cabo USB** e um computador, ou outro jeito de passar o arquivo para o tablet.

!!! info "O aplicativo funciona sem internet"
    Depois de instalado, o MNEMA não usa a internet para nada. Os exames, os desenhos e os
    resultados ficam guardados **só no tablet**. A internet só é necessária para baixar o
    arquivo de instalação.

## 2. Baixar o aplicativo

1. No computador ou no próprio tablet, abra a página de versões do aplicativo:
   [github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/releases](https://github.com/fga-eps-mds/2026.2-UNB-FCTE_UNIEURO_MED-APP/releases).
2. Procure a versão marcada como **Latest**. É a versão mais recente indicada para uso.
3. Em **Assets**, toque no arquivo que começa com `MED-` e termina em `.apk`
   (por exemplo, `MED-v2.1.0.apk`). O download começa.

![Página de versões do aplicativo no GitHub, com a versão mais recente e a seção Assets](../assets/imagens/manual-instalacao/01-baixar-apk.png)

<!-- Imagem provisória: mostra uma pré-release, sem o .apk em Assets. Trocar por um print da
release final (Latest, com o MED-vX.Y.Z.apk em Assets), tirado numa janela anônima, sem os
botões de administração do repositório. -->


!!! warning "Use só a versão marcada como Latest"
    As versões marcadas como **Pre-release** são de teste da equipe e não devem ser
    instaladas no tablet de uso.

## 3. Passar o arquivo para o tablet

Se você baixou o arquivo **no próprio tablet**, pule para a seção 4: ele fica na pasta
**Downloads**.

Se baixou **no computador**:

1. Ligue o tablet ao computador pelo cabo USB.
2. No tablet, puxe a barra de notificações e toque na notificação do USB. Em
   **Usar USB para**, escolha **Transferir arquivos**.
3. No computador, copie o arquivo `.apk` para a pasta **Download** do tablet.
4. Desconecte o cabo.

![Tela Configurações de USB do tablet, com a opção Transferir arquivos marcada em Usar USB para](../assets/imagens/manual-instalacao/02-transferencia-de-arquivos.png)

## 4. Instalar

1. No tablet, abra o aplicativo **Meus Arquivos** (em outros tablets, **Arquivos**) e entre
   em **Downloads**.
2. Toque no arquivo `MED-...apk`.
3. Na primeira vez, aparece o aviso **Permissão necessária**: o tablet não instala
   aplicativos dessa fonte sem autorização. Toque em **Configurações**.

    ![Aviso Permissão necessária do Meus Arquivos, com os botões Cancelar e Configurações](../assets/imagens/manual-instalacao/03-permitir-desta-fonte.png)

4. Na tela **Instalar apps desconhecidos**, ligue a chave **Autorizar permissão** e volte.
   Em outros tablets, a chave pode se chamar **Permitir desta fonte**.

    ![Tela Instalar apps desconhecidos do Meus Arquivos, com a chave Autorizar permissão ainda desligada](../assets/imagens/manual-instalacao/03b-permitir-desta-fonte-chave.png)

5. Volte para o arquivo. Na janela **Instalar este app?**, com o nome **projeto-unieuro**,
   toque em **Instalar**.

    ![Janela Instalar este app?, com o app projeto-unieuro e os botões Cancelar e Instalar](../assets/imagens/manual-instalacao/04-instalar.png)

6. Em alguns tablets, aparece um aviso do **Play Protect**, porque o aplicativo não vem da
   loja. Se aparecer, toque em **Mais detalhes** e depois em **Instalar mesmo assim**.
7. Quando a instalação terminar, o tablet avisa que o app foi instalado. Toque em **Abrir**
   para começar, ou em **Concluído** para abrir depois. Na tela de aplicativos do tablet, o
   MNEMA aparece com o nome **projeto-unieuro**.

<!-- Os nomes dos botões mudam um pouco conforme a marca e a versão do Android. Confira no
tablet e ajuste o texto ao que aparece nele. -->

## 5. Atualizar para uma versão nova

Para atualizar, instale o arquivo da versão nova **por cima** da que já está no tablet,
repetindo as seções 2 a 4. **Os dados continuam**: contas, pacientes e exames não são apagados.

A versão nova precisa ser **mais recente** que a instalada. Se você tentar instalar uma
versão mais antiga, o Android não deixa.

!!! warning "Quem tem a v2.0.0 ou uma versão anterior precisa desinstalar antes"
    A partir da v2.1.0, o aplicativo passou a ser assinado com outra chave. O Android não
    instala uma assinatura diferente por cima da antiga: com a **v2.0.0 ou uma versão
    anterior** no tablet, ele mostra **"Aplicativo não instalado"**, mesmo com uma versão
    mais recente. Nesse caso, é preciso desinstalar o MNEMA e instalar a versão nova do zero.
    Daí em diante, as próximas versões instalam por cima normalmente.

    **Desinstalar apaga todos os dados do MNEMA no tablet**: contas, pacientes, exames e
    resultados. O tablet não guarda cópia de segurança desses dados. Antes de desinstalar,
    fale com o responsável pela pesquisa e exporte os exames em XML.

!!! danger "O XML não volta para o aplicativo"
    O arquivo XML serve para guardar e analisar os exames **fora do tablet**. Ele **não pode
    ser importado de volta** no MNEMA: depois de desinstalar, os exames exportados não
    reaparecem no aplicativo.

## 6. Primeiro acesso

### Configurar o administrador (só na primeira vez)

Num tablet novo, a primeira conta a criar é a do **administrador**: o coordenador da
pesquisa, que gerencia as contas dos médicos e vê os exames de todos. Isso é feito uma única
vez, por quem prepara o tablet.

1. Abra o MNEMA. Na tela de entrada, toque em **CONFIGURAR ADMINISTRADOR**. Essa opção só
   aparece enquanto o tablet não tem um administrador.
2. Preencha **NOME COMPLETO**, **E-MAIL**, **CRM** com a UF (por exemplo, `12345/DF`) e
   **CPF** do coordenador.
3. Toque em **Criar administrador**.
4. O aplicativo mostra a **senha provisória**. **Anote-a**: ela não aparece de novo. Entregue
   a senha ao coordenador em particular.
5. Toque em **Ir para o login**.

![Tela Configurar administrador do MNEMA, com os campos do coordenador preenchidos com dados de exemplo](../assets/imagens/manual-instalacao/05-configurar-administrador.png)

!!! warning "Se o tablet já tem um administrador"
    A opção **CONFIGURAR ADMINISTRADOR** some depois da primeira configuração. Um novo
    administrador só pode ser criado por outro administrador, pela área do superusuário.

### Primeiro acesso do administrador

1. Na tela de entrada, digite o **e-mail** do coordenador e a **senha provisória**.
2. Toque em **ENTRAR**. O aplicativo abre a tela **Crie a sua senha**.
3. Digite a **SENHA PROVISÓRIA**, a **NOVA SENHA** e a **CONFIRMAR NOVA SENHA**. A senha nova
   precisa ser diferente da provisória.
4. Toque em **Salvar e continuar**. Daqui em diante, o coordenador entra sempre com a senha nova.

Enquanto a senha provisória não for trocada, o aplicativo não libera nenhuma outra tela.

!!! info "Vários tablets"
    Configure o administrador em **um tablet só** e leve os dados para os outros pela
    sincronização entre tablets. Assim, todos ficam com o mesmo administrador. Sincronize
    **depois** de o coordenador trocar a senha provisória.

    A opção **Sincronizar tablets** só aparece **depois de entrar** no aplicativo. Por isso,
    nos outros tablets, **crie antes uma conta de médico** (veja a seção seguinte) e entre
    com ela para sincronizar.

    Se a conta for da **mesma pessoa** que já tem conta no primeiro tablet, use **os mesmos
    dados**: o mesmo **CPF**, o mesmo **CRM com a UF** e o mesmo **e-mail**. É assim que a
    sincronização reconhece que as duas contas são de uma pessoa só. Com dados diferentes, a
    conta do outro tablet não é juntada e fica de fora da troca.

### Criar a conta do médico

1. Abra o MNEMA. A primeira tela é a de entrada.
2. Toque em **CRIAR CONTA**.
3. Preencha nome completo, e-mail, CRM com a UF (por exemplo, `12345/DF`), CPF, senha e a
   confirmação da senha.
4. Toque em **CRIAR CONTA**. O aplicativo confirma e volta para a tela de entrada.

![Tela de criação de conta do MNEMA com os campos preenchidos com dados de exemplo](../assets/imagens/manual-instalacao/06-criar-conta.png)

### Entrar

1. Digite o e-mail e a senha da conta.
2. Toque em **ENTRAR**.

A entrada pode levar alguns segundos. Isso é normal: o aplicativo protege a senha com um
cálculo demorado de propósito.

!!! warning "Não salve a senha no Google"
    Se o tablet perguntar se deve salvar a senha na conta do Google, toque em **Agora não**.
    Salvar a senha tira a credencial do tablet e a deixa ligada à conta do Google.

## 7. Recomendações de uso

- **Os dados ficam só no tablet.** Nada é enviado para fora automaticamente.
- **A exportação em XML** dos exames é feita pelo médico, quando ele pedir, pelo próprio
  aplicativo. O XML não pode ser importado de volta no MNEMA.
- **O paciente nunca vê o escore.** Ao fim do teste, o paciente devolve o tablet, e o médico
  confirma com os **quatro primeiros dígitos do CPF** dele para ver o resultado.
- **O resultado é apoio à decisão e não é diagnóstico.**
- **Mantenha o tablet com bloqueio de tela** e não o empreste para outro uso.
- **Não limpe os dados do aplicativo** nas configurações do Android: isso apaga os exames,
  como a desinstalação.

## 8. Problemas comuns

| O que aparece | O que fazer |
|---|---|
| **"Aplicativo não instalado"** | Confira se o arquivo é de uma versão **mais recente** que a instalada. Se for, e o tablet tiver a **v2.0.0 ou uma versão anterior**, a assinatura mudou: veja o aviso da seção 5 e fale com a equipe antes de desinstalar |
| A opção **Sincronizar tablets** não aparece | Ela só aparece depois de entrar. Crie uma conta de médico no tablet e entre com ela (veja "Vários tablets", na seção 6) |
| **"Não é possível abrir o arquivo"** | O download pode não ter terminado. Baixe o arquivo de novo |
| O Android não deixa instalar | Ligue a chave **Autorizar permissão** (ou **Permitir desta fonte**), na seção 4, passo 4 |
| A instalação é bloqueada mesmo com a permissão | Nos tablets Samsung, o **Bloqueador automático** impede instalar apps de fora da loja. Desligue-o em **Configurações → Segurança e privacidade → Bloqueador automático**, instale e ligue de novo |
| O arquivo não aparece no tablet | Procure em **Downloads** pelo aplicativo **Meus Arquivos** (ou **Arquivos**). Se copiou pelo computador, confira se foi para a pasta **Download** do tablet |
| **"Espaço insuficiente"** | O aplicativo inclui o modelo de IA e ocupa algumas centenas de MB. Libere espaço no tablet e tente de novo |
| A entrada demora | É normal levar alguns segundos. Espere sem tocar de novo no botão |
| Esqueci a senha | Use a opção de recuperar a senha na tela de entrada. Ela pede o CPF e o CRM da conta |

Se o problema continuar, fale com a equipe do projeto e informe a mensagem que apareceu na tela.

## Histórico de versões

| Versão | Descrição | Autor(es) | Data | Revisor(es) | Data de Revisão |
|---|---|---|---|---|---|
| 1.0 | Criação da página contendo o manual | [Henrique Galdino Couto](https://github.com/hgaldino05) | 29/11/2026 | [Gabriel Lopes](https://github.com/brzgab) | 29/11/2026 |
| 1.1 | Aviso da assinatura nova para quem tem a v2.0.0 ou anterior, o XML que não volta para o aplicativo e a conta de médico nos outros tablets antes da sincronização | [Henrique Galdino Couto](https://github.com/hgaldino05) | 30/11/2026 | [Artur Mendonça](https://github.com/ArtyMend07) | |
