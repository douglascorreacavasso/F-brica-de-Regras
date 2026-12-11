# Publicação — MRE 31.6.0

Repositório existente: https://github.com/douglascorreacavasso/F-brica-de-Regras. Trabalhe na versão mais recente; não crie um segundo repositório. Não é necessária uma Release para o instalador online Windows: o arquivo `Instalar_Windows.exe` está na raiz e é idêntico a `downloads/Instalar-MRE-Windows-x64.exe` e a página usa URL relativa. No GitHub Pages selecione a branch e a raiz `/(root)`. Não publique backups privados. O arquivo EXE está abaixo do limite individual de 100 MB do GitHub.

Execute **Windows — validar instalador local** em Actions. Esse fluxo executa o EXE entregue e verifica a instalação, arquivando os relatórios. O runner não é um Windows limpo de consumidor. Não declare homologação só por compilar ou por o runner aprovar.

A rotina anterior **Distribuição desktop — compilação de candidata (sem publicação)** é acionada por alterações relevantes e pode produzir pacotes congelados de Windows, Linux e macOS em runners nativos. Não publica Release automaticamente. Consulte a [matriz consolidada](../documentos/HOMOLOGACAO.md).

Para reconstruir o instalador Windows online: `python scripts/build-local-windows.py` (Go 1.23+, Python, sem dependências extras). O script gera payload, ícone PE, launcher e EXE com hash. Teste `node scripts/test-portal.js` e `cd instalador/local && go test -v ./...`. Revise logs, teste em Windows 10/11 sem runtime, com rede, sem administrador, e com atualização anterior antes de liberar aos beta testers.
