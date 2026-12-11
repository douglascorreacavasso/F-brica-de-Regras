# Verificação — MRE 31.6.0

Execute `VERIFICAR_WINDOWS.bat` após instalar. O novo verificador usa a versão apontada por `ativo.json`, executa a suíte dos motores e o autoteste real (texto, imagem, WAV, FLAC, vídeo, SQLite, oito aulas e, no Windows, identidade nativa da janela). O relatório não utiliza a base real.

`downloads/SHA256-Windows.txt` contém o hash do EXE incluído. No PowerShell, compare com `Get-FileHash .\downloads\Instalar-MRE-Windows-x64.exe -Algorithm SHA256`.

O processo online e o autoteste instalado passaram no runner Windows do GitHub; o launcher normal, atalhos e instalação limpa de consumidor não foram homologados. Veja `documentos/HOMOLOGACAO.md`. A validação automatizada de Linux e os testes simulados são descritos em `docs/validacao-31.6/`. A versão não é homologada para distribuição final.
