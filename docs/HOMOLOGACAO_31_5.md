# Homologação 31.5.0 — candidata, não aprovada para distribuição

## Correções desta rodada
- Extração TAR/GZIP e ZIP implementada no próprio recuperador, sem delegar a tar/ditto. Arquivos regulares, diretórios e links relativos internos POSIX (criados depois de todas as escritas); links Windows, travessia, nomes reservados, colisões explícitas, hardlinks, links quebrados/cíclicos e estouro de orçamento são rejeitados. Diretório privado e novo a cada tentativa. Limites: 2 GiB de conteúdo regular e 100 mil entradas. Não é auditoria de segurança completa. O manifesto local é confiável somente se obtido de fonte oficial; SHA-256 não substitui assinatura digital.
- Versão ativa gravada em `~/FabricaDeRegras/ativo.txt` por arquivo temporário e rename, somente após dois autotestes. Cada instalação usa pasta independente; não apaga bases nem versões anteriores. Se faltar pacote, a alternativa nativa disponível pode ser baixada e verificada, mas precisa de instalação e confirmação manual; não se sobrescreve automaticamente uma instalação antiga. `--verify-installed` revalida sem rede e exige oito chaves didáticas e cinco modalidades, além da identidade nativa no Windows.
- Pipeline gera candidata como artefato, sem publicar Release. Site exige registro de homologação além do manifesto e instalador; presença do arquivo não é prova independente. Não publique esse registro antes de conferir todas as evidências. A disponibilidade de runners não garante máquinas de usuário limpas.
- Pacote ZIP Mac deve preservar symlinks, conforme a documentação do PyInstaller. Mudança de empacotamento ainda não testada no Mac.

## Evidências da sessão
`validacao-31.5/`: Go (incluindo os 10 mil ciclos originais de quatro verificações de manifesto/caminhos; novos casos TAR, ZIP, symlinks, limites, rollback e relatório), teste de corrida Go, regressão Python (58 testes), GUI virtual (oito cenários), portal Node (DOM simulado), resolver (16 combinações simuladas), integração com código-fonte real em Linux, tentativa de obter PyInstaller. A integração usou Python e bibliotecas preexistentes; não é pacote congelado. Não foi executada nova bancada de regras de 100 mil ciclos nesta versão.

## Matriz obrigatória — preencher em máquinas limpas, por artefato e hash
| Plataforma | Compilação nativa do aplicativo | Instalação em máquina limpa | Uso, ícones, offline, atualização, remoção | Estado |
|---|---|---|---|---|
| Windows 10 x64 | pendente | pendente | pendente | BLOQUEADO |
| Windows 11 x64 | pendente | pendente | pendente | BLOQUEADO |
| Ubuntu 22.04 x64 | pendente | pendente | pendente | BLOQUEADO |
| Ubuntu 24.04 x64 | pendente | pendente | pendente | BLOQUEADO |
| macOS Intel | pendente | pendente | pendente | BLOQUEADO |
| macOS Apple Silicon | pendente | pendente | pendente | BLOQUEADO |

Em cada máquina: sem runtime instalado, conta comum, caminho com espaços e Unicode, rede indisponível/lenta, disco insuficiente, download interrompido, proxy, atualização, reparo e desinstalação, interrupção durante instalação, validação de dados preservados, ícones reais, execução dos oito cenários, exportação, reinício e execução offline. Registrar SO/versão, hardware, SHA-256 do artefato, caso, status, logs e evidência. Sistemas e arquiteturas não listados não estão homologados. Assinatura digital Windows/macOS, verificação de origem do manifesto e análise de licenças são pendências. Nenhum resultado simulado substitui caso real.

## Gate de publicação
O fluxo da versão 31.5.0 **não publica automaticamente**. Baixe o artefato de candidata, execute a matriz, documente os resultados e confira os hashes. Só após aprovação humana crie manualmente uma Release com os instaladores correspondentes, SHA256SUMS.txt e HOMOLOGACAO.json contendo versão, SHA dos artefatos e registros de todos os testes. Não há HOMOLOGACAO.json aprovado nesta entrega. O portal verifica a presença dos três arquivos, não certifica a autenticidade do registro. Não disponibilize instaladores de plataforma ainda não validada. Caso falhe, corrija e repita a matriz pertinente; não declare sucesso.

Fontes consultadas: https://pyinstaller.org/en/latest/common-issues-and-pitfalls.html ; https://go.dev/blog/osroot (API Go 1.24, não utilizada nesta implementação Go 1.23); https://docs.github.com/en/actions/reference/runners/github-hosted-runners .
