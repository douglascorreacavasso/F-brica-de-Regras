# Instalação local — MRE 31.6.0

## Windows 10/11 x64 — instalador online incluído

1. Extraia o ZIP inteiro. Execute `Instalar_Windows.exe` na raiz ou `INSTALAR_WINDOWS.bat` (o EXE é independente e incorpora o código, o ícone e o launcher).
2. O instalador procura Python 3.11–3.13 de 64 bits com Tcl/Tk. Se nenhum perfil passar, baixa a versão oficial 3.13.17, confere SHA-256 publicado e executa instalação para o usuário atual, sem mudar PATH.
3. Para cada runtime, prepara um venv isolado, baixa wheels de um perfil completo pelo PyPI, instala offline a partir dos wheels baixados, confere dependências, roda a suíte e o autoteste multimodal com os oito cenários. A versão ativa só é alterada após aprovação.
4. Abra `ABRIR_WINDOWS.bat`, o menu Iniciar (se o atalho for criado), ou `%LOCALAPPDATA%\FabricaDeRegras\instalacao-local\FabricaDeRegras.exe`.

Não é necessário publicar uma Release nem instalar Python manualmente. É necessária internet se o ambiente ainda não estiver preparado; o instalador não é um pacote offline com todas as bibliotecas. O executável do aplicativo é um launcher nativo que inicia o Python isolado, não um aplicativo congelado pelo PyInstaller. O arquivo `downloads/SHA256-Windows.txt` permite conferir a integridade.

## Diagnóstico
- Log: `%LOCALAPPDATA%\FabricaDeRegras\instalacao-local\instalacao.log`.
- Log do instalador Python: `python-setup.log` no mesmo diretório.
- Saída do app: `execucao.log`. Verificação: `VERIFICAR_WINDOWS.bat`.
- Em caso de interrupção, feche outros instaladores. Se não houver nenhum processo ativo e o instalador indicar lock residual, remova somente a pasta `instalando.lock` nesse diretório e repita. Não apague `ativo.json` nem `versoes`.
- Se a rede estiver bloqueada ou faltar permissão, corrija a causa e tente novamente. Não desative proteções. O instalador não tem assinatura digital própria. Não executa instalador Python com hash divergente.

## Linux e macOS
Os motores e os scripts nativos anteriores continuam presentes; os pacotes completos ainda não foram homologados. A página não oferece downloads inexistentes. Os scripts Unix informam a situação sem redirecionar para uma Release não publicada.

## Estado real
A compilação cruzada do instalador Windows é real, mas não equivale à instalação em Windows limpo. O run Windows 48803285730 passou com o instalador online existente e runtime privado. Consulte `documentos/HOMOLOGACAO.md`; o runner não é uma estação Windows 10/11 limpa.
