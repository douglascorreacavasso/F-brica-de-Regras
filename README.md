# Fábrica de Regras — MRE 31.6.0

Aplicativo desktop de engenharia do conhecimento, idealizado e desenvolvido por **Douglas Corrêa Cavasso**, com apoio de ferramentas de IA. Contato: **douglas.cavasso@opet.edu.br**.

[English](README.en.md) · [Página em inglês](index.en.html) · [Homologação atual](documentos/HOMOLOGACAO.md)

## Instalação direta no Windows

[Baixar instalador Windows x64 online (candidato)](Instalar_Windows.exe) · [SHA-256](downloads/SHA256-Windows.txt) · [Página do projeto](index.html).

Extraia o ZIP inteiro e execute `Instalar_Windows.exe` na raiz ou `INSTALAR_WINDOWS.bat`. Não precisa abrir GitHub, criar uma Release ou instalar Python manualmente. O instalador inclui o código do aplicativo e procura/prepara o runtime, instala bibliotecas de perfis completos e executa os testes antes de ativar. Necessita de internet para baixar componentes ausentes. `ABRIR_WINDOWS.bat` abre o aplicativo instalado e `VERIFICAR_WINDOWS.bat` repete o autoteste. [Manual de instalação](INSTALACAO.md) · [Verificação](VERIFICACAO.md).

**Estado real:** o EXE do instalador e o launcher nativo foram compilados para Windows x64; não são placeholders. O aplicativo executa localmente no ambiente Python isolado. O binário existente foi instalado e verificado no runner Windows do GitHub (run 48803285730); não possui assinatura de distribuição e não foi homologado em instalação limpa de Windows 10/11 de usuário. Linux e macOS conservam os scripts de compilação nativa, mas não possuem instaladores completos homologados neste ZIP. Não há promessa de instalação universal.

## Objetivo e funcionalidades

Descobrir, organizar, validar e evoluir regras reutilizáveis a partir de dados locais, independentemente do NERAEL, permitindo futura exportação de conhecimento para sua memória/grafo. A fábrica não é um serviço web.

- Indução de regras proposicionais, condicionais textuais e limiares numéricos.
- Grafos: composição de relações, inferência de alcance, identidades e restrições.
- Eventos: sucessões por caso, precedência, resposta e contraexemplos.
- Entrada multimodal: texto, CSV/JSON, imagens, WAV/FLAC e vídeo, com perfis técnicos e hipóteses limitadas.
- SQLite persistente, evidências, versionamento, governança, exportação JSON de regras candidatas.
- Interface violeta/dourada, análise imediata, biblioteca, histórico, visão geral; botões opcionais Como funciona? e Modo aula. Oito cenários didáticos em base temporária.

A interpretação semântica profunda, causalidade, integração operacional com NERAEL e homologação multiplataforma completa ainda não foram concluídas. Candidatos não são autorizações. Os resultados históricos de testes programáticos não provam ausência de defeitos.

## Organização

- `index.html`, `index.js`, `instalacao.html`: portal estático, com download relativo existente; não depende de GitHub Releases.
- `INSTALAR_WINDOWS.bat`, `ABRIR_WINDOWS.bat`, `VERIFICAR_WINDOWS.bat`: entrada do usuário.
- `downloads/`: instalador Windows real e hash, recuperador Linux histórico (não é pacote completo).
- `PROGRAMA/`: motores, interface, testes, registros históricos.
- `instalador/local/`: fonte Go do instalador e do launcher, payload gerado.
- `instalador/bootstrap/`: recuperador da distribuição portátil anterior.
- `scripts/`: build, testes e rotinas de publicação.
- `.github/workflows/`: validação Windows e compilação nativa de candidatas.
- `docs/`: arquitetura, manuais, relatórios, fontes e documentação histórica.
- `assets/`, `exemplos/`, `original_mcr/`: ícones, dados didáticos e módulos preservados.

## Desenvolvimento e homologação

`python scripts/build-local-windows.py` gera o EXE online com Go e ícone incorporado. `node scripts/test-portal.js` verifica o portal. `cd instalador/local && go test -v ./...` executa testes de recuperação. Os motores podem ser testados com as dependências apropriadas: em `PROGRAMA/`, `python -X utf8 -m unittest test_evidencia test_descoberta test_fabrica_v29 test_motores_v28_1 test_laboratorio`.

[Documentação para GitHub](docs/GITHUB.md) · [Arquitetura](docs/ARQUITETURA.md) · [Uso](docs/USO.md) · [Beta tester](docs/BETA_TESTER.md) · [Histórico](CHANGELOG.md) · [Direitos](DIREITOS.md).

O código e o instalador online estão no repositório. Não há GitHub Release final. O RAR original privado fica nos backups anteriores e não deve ser enviado ao GitHub. Esta versão continua candidata até homologação integral.
