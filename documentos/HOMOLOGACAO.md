# Homologação consolidada — MRE 31.6.0, revisão de distribuição

Data: 11/12/2026. Autoria: Douglas Corrêa Cavasso. Base auditada: commit 2414037ed0fccc98c20219b8b433bf236e0e4f6b.

## Evidências verificadas
- [Execução Windows 48803285730](https://github.com/douglascorreacavasso/F-brica-de-Regras/actions/runs/48803285730), job 150046757405: concluído com success. O log registra instalação online, instalação com runtime privado 3.13.17, pip check, 58 testes OK, autoteste instalado e verificação aprovada. O workflow usa windows-2025, não uma estação Windows 10/11 limpa. Não há confirmação de abertura normal pelo launcher (usou --no-launch).
- [Diagnóstico do run](https://github.com/douglascorreacavasso/F-brica-de-Regras/actions/runs/48803285730/artifacts/16533745047), sujeito à retenção do GitHub.
- A API de Releases retornou lista vazia na auditoria. O instalador online está presente no repositório; a revisão coloca uma cópia do mesmo blob na raiz, sem recompilar o binário.
- Capturas reais históricas em docs/capturas; não são prova de homologação visual atual.
- Regressões históricas e relatórios preservados em PROGRAMA/RESULTADOS e docs.

- Revisão publicada no commit 391bfe1d7c4d35c240352002f3e3de6d156fa569; releitura do HEAD confirmou o commit.
- 48 referências locais nas três páginas verificadas contra a árvore Git, nenhuma ausente; 20 asserções executadas no JavaScript real com respostas HTTP simuladas, todas aprovadas.
- EXE da raiz e cópia em downloads têm o mesmo blob Git (69f721d4dff9a9c4f051988636bb8f35407d552b, 8.821.248 bytes). Cópia local com o mesmo blob: SHA-256 99258d5bff05c9c29c3fb639df41a3c836edbdc7b4fd102f643b65a5148bcc40.
- Fonte atualizada do recuperador Go: blob dec67b302f71294836bb281b00aa3deaf208b714, igual à cópia local testada no Linux. `go test -count=1 -json ./...`: 38 testes/subtestes aprovados, zero falhas.
- Novos runs: [Windows online](https://github.com/douglascorreacavasso/F-brica-de-Regras/actions/runs/48804874016) e [distribuição nativa](https://github.com/douglascorreacavasso/F-brica-de-Regras/actions/runs/48804874103). Resultados devem ser consultados nos próprios runs; não são aprovação antecipada.

## Matriz do protocolo
| Requisito | Estado | Evidência / critério |
|---|---|---|
| Instalação online no runner Windows | APROVADO | Run acima, binário original |
| Runtime privado no runner Windows | APROVADO | Log 3.13.17, venv e pip check |
| 58 testes e autoteste instalado no runner | APROVADO | Log do job |
| Estrutura de distribuição anterior | REPROVADO | Atalhos legados iniciavam Python global; URL do bootstrap apontava para repositório com nome incorreto; workflow de Release antigo |
| Referências locais e seleção do portal | APROVADO | 48 referências e 20 asserções simuladas; não equivale a GitHub Pages publicado |
| Recuperador: regressão Go Linux | APROVADO | 38 testes/subtestes, fonte conferida por blob |
| Atalhos e CI revisados | NÃO TESTADO | Verificar nova execução e links públicos |
| Disponibilidade pública GitHub Pages | NÃO TESTADO | Não foi possível acessar o endereço pela ferramenta de verificação |
| Windows 10/11 limpo sem Python | NÃO TESTADO | VM descartável de cada sistema |
| Instalador congelado offline, atualização, reparo, rollback, desinstalação | NÃO TESTADO | Executar pacote final em ambiente limpo, falhas e restauração |
| Linux x64 e macOS Intel/ARM64 | NÃO TESTADO | Build e instalação nativos, sem dependências do usuário |
| Ícone real barra/dock, visual e acessibilidade | NÃO TESTADO | Inspeção visual e teste de launcher normal |
| Português integral e inglês integral | REPROVADO | Interface e aulas ainda em PT; página e README em EN são parciais |
| Tooltips em todos os controles | NÃO TESTADO | Inventário de controles e navegação por teclado |
| Licença de distribuição | NÃO TESTADO | Decisão do autor; não inventar licença |
| Desempenho, segurança de dependências, instalação offline | NÃO TESTADO | Evidências específicas requeridas |
| Release pública final | REPROVADO | Nenhuma Release publicada |
| Suporte móvel nativo | NÃO APLICÁVEL | Aplicativo desktop; portal responsivo é somente apresentação |

## Decisão
**NÃO HOMOLOGADO PARA ENTREGA FINAL.** Não declarar sucesso de um novo CI enquanto não houver resultado. O fluxo de distribuição gera artefatos candidatos; a antiga publicação automática de tag 31.2.0 foi removida. A versão do binário online permanece 31.6.0. A organização e documentação são revisão dessa versão, não uma nova compilação do aplicativo.
