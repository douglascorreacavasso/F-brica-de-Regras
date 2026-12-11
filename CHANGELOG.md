## 31.6.0 — correção do instalador local

## 31.6.0 — revisão de distribuição (11/12/2026)
- Instalador existente também na raiz; aliases antigos passam a usar instalação e abertura reais.
- Portal verifica disponibilidade HTTP, sem redirecionar para Release ausente; página e README em inglês, capturas históricas e matriz de homologação.
- CI de candidatos, sem publicação de tag obsoleta; fonte do recuperador corrigida para o repositório real e offline por padrão.
- Binário e motores 31.6.0 preservados. O run Windows anterior passou; homologação integral continua aberta.


- Inclusão do instalador online Windows x64 real no ZIP; remoção do redirecionamento para Release inexistente.
- Código embutido, launcher, perfis isolados, hash oficial de Python, testes e log local.
- Portal com download relativo real e estado explícito de plataformas não homologadas.

# MRE 31.4.0 — candidata de recuperação

## 31.5.0 — candidata de homologação
Extração ZIP/TAR protegida e limitada, preservação de links POSIX internos, versão ativa transacional, verificação sem rede, testes de rollback e integração Linux com runtime existente. Publicação automática bloqueada; matriz nativa pendente.

- Perfis isolados e alternativas de dependências, UTF-8 explícito, verificação de runtime.
- Recuperador independente com SHA-256, tentativas de rede limitadas, instalação isolada e dois autotestes.
- Portal não oferece DEB anterior sem homologação.
- Matriz nativa e bloqueios de publicação; homologação real pendente.

# 31.3.0 — Distribuição multiplataforma

- Portal com index.js na raiz e seleção de sistema; Release única com Windows, Linux e dois Macs.
- DEB real com dependências APT; workflows e verificação por plataforma.
- Motores, modo normal e aula preservados.

## 31.2.1 — Correção da identidade Windows

- Ícone explícito na janela existente e nos HWNDs externos via WM_SETICON, com leitura de volta via WM_GETICON.
- Identidade e recurso do ícone no Shell (IPropertyStore), com leitura de volta.
- Launcher prioriza executável local compilado; modo fonte continua disponível.
- Teste de distribuição Windows exige os dois ícones nativos e propriedades do Shell confirmadas.
- Nenhum motor, banco, modo aula ou tela operacional removido. Homologação visual Windows pendente.

# Histórico de versões

## 31.2.0 — trabalho direto, ajuda e aula opcionais (11/12/2026)

- Abre na tela real de análise, sem tutorial obrigatório nem convite de treinamento na área principal.
- Dois botões independentes no cabeçalho: Como funciona? e Modo aula. Retorno à tela de trabalho anterior, preservação de resultados e seleção.
- Visão geral operacional, atividade recente, contadores da sessão e divisão ajustável entre resultados e evidências.
- Paleta violeta/dourada refinada e hierarquia visual mais sóbria. Oito cenários e motores preservados.
- Testes de navegação, análise durante ajuda, retorno e isolamento do laboratório; compilação Windows pendente.

## 31.1.0 — interface e laboratório beta (11/12/2026)

- Dashboard, navegação, biblioteca persistente, histórico e ajuda.
- Oito cenários sintéticos executáveis com avaliação automática e manual em banco temporário separado.
- AppUserModelID estável registrado antes da janela Tk e atalhos Windows com o mesmo identificador e ícone.
- Motores centrais preservados. Compilação e validação da barra de tarefas Windows dependem de execução no Windows.

## 31.0.1 — distribuição GitHub (11/12/2026)

- Portal `index.html` e página `instalacao.html`, identidade violeta/dourada e ícone SVG/PNG/ICO.
- Documentação de uso, arquitetura, contato, publicação e testes.
- Entrada desktop, scripts PyInstaller/Inno Setup e workflow Windows com gate de regressão, instalação, desinstalação e publicação opcional.
- Material original preservado no ZIP; excluído da publicação Git por padrão.
- Motores centrais MRE31 preservados; alteração de interface limitada ao ícone.
- 56 regressões, GUI virtual e smoke test de mídia/persistência aprovados em Linux. Verificação estática de links, YAML e JavaScript aprovada. Navegação Chromium bloqueada pela política do ambiente; layout não homologado visualmente. EXE ainda não compilado.

Versões 29, 30 e 31: veja `docs/historico/` e `PROGRAMA/RESULTADOS/`.
