# Publicação no GitHub e compilação Windows

## Preparar repositório

1. Extraia o ZIP completo. Guarde `ORIGINAL_INTEGRAL/` localmente. Ele contém o RAR recebido, acima do limite de 100 MiB por arquivo do GitHub. O `.gitignore` impede sua inclusão automática. Não force a inclusão. O checksum desse RAR acompanha o backup.
2. Crie ou selecione um repositório no GitHub Desktop. Use a raiz que contém `README.md`, `index.html`, `.gitignore` e `.github/`. Se for copiar arquivos para outro repositório, inclua também os arquivos ocultos. Não copie a pasta `.git` de outro projeto.
3. Revise direitos, privacidade e material de terceiros em `original_mcr`, histórico e resultados antes de publicar. A licença definitiva é decisão do autor.
4. Faça commit e push. O nome sugerido é `FABRICA-DE-REGRAS`; se optar por outro, o site identifica automaticamente o repositório em GitHub Pages padrão. Para abertura local ou domínio próprio, edite `assets/site-config.js`.

## Gerar o instalador automaticamente

1. No GitHub, abra **Actions** → **Windows — validar e gerar instalador** → **Run workflow**.
2. Para testar sem publicar, deixe `publicar` desmarcado. O runner Windows x64 instala dependências, roda a suíte de regressão, gera o programa PyInstaller, testa mídia/Tk, compila o Inno Setup, instala, verifica e desinstala o pacote em diretório temporário.
3. Se aprovado, baixe o artefato `FabricaDeRegras-Windows-x64` na página da execução. Ele contém o `.exe`, SHA256 e o relatório do smoke test instalado.
4. Para publicação, rode novamente marcando `publicar` ou crie a tag `v31.2.0` e faça push. A etapa de Release só roda se o build tiver sucesso. Ela cria a Release `v31.2.0`, sem sobrescrever uma existente. Se a tag/Release já existir, use o fluxo de uma nova versão e atualize nome/versão no workflow, no instalador e no site. Repositórios podem restringir Actions e permissões; confira configurações se houver erro.
5. No repositório, confirme **Releases** e o arquivo `FabricaDeRegras-Setup-x64.exe`, acompanhado de `SHA256SUMS.txt`. Teste em um Windows real antes de divulgar.

## Publicar página inicial

Settings → Pages → Build and deployment → Deploy from a branch → `main` → `/(root)` → Save. Abra o endereço fornecido pelo GitHub. O `index.html` contém a apresentação; `instalacao.html` contém o guia. O site usa URLs relativas para os arquivos do projeto e link para Releases, sem depender de servidor próprio. A página indica que o download depende de publicação prévia. Para GitHub Pages privado/customizado, ajuste `assets/site-config.js`.

## Build no próprio Windows

Instale Python 3.11 x64 e Inno Setup 6 de fontes oficiais. Abra PowerShell na raiz e rode `./scripts/build-windows.ps1` (se a política local bloquear, use um terminal autorizado pela organização; não altere permanentemente a política de segurança). O script usa `.venv`, instala versões diretas especificadas e cria `dist/FabricaDeRegras/FabricaDeRegras.exe` e `releases/FabricaDeRegras-Setup-x64.exe`. Depois execute `./scripts/test-installer.ps1` **em uma VM/ambiente limpo de teste**, sem uma instalação anterior, porque o teste usa o mesmo AppId e desinstala ao final. Não rode o teste em um computador com instalação importante. O instalador não inclui o backup original nem os relatórios de pesquisa históricos. O código-fonte completo continua no repositório.

## Referências oficiais

- [PyInstaller](https://pyinstaller.org/en/stable/)
- [Inno Setup](https://jrsoftware.org/isinfo.php)
- [GitHub Pages: fonte de publicação](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub: arquivos grandes](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

A compilação Windows e a publicação ainda não foram executadas nesta entrega. O instalador não é assinado digitalmente. As versões das dependências diretas são fixadas, mas dependências transitivas não possuem lock completo; revisar atualizações e avisos de segurança antes da release.

## Identidade da barra de tarefas

A versão 31.2.0 registra `DouglasCavasso.FabricaDeRegras.Desktop` antes de criar a janela Tk, aplica o ICO e PNG, e configura o mesmo AppUserModelID nos atalhos Inno Setup. A compilação incorpora o ICO ao EXE. O smoke test Windows verifica o identificador do processo e a aplicação do ícone; a aparência efetiva na barra de tarefas ainda precisa ser conferida em Windows real. Atalhos antigos fixados do Python podem conservar o ícone anterior; desafixe-os e abra o EXE instalado pelo menu Iniciar. Referências: [Microsoft AppUserModelIDs](https://learn.microsoft.com/en-us/windows/win32/shell/appids), [Inno Setup Icons](https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm).
