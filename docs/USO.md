# Guia de instalação e uso local

## Windows — usuário final

1. Acesse Releases do repositório publicado e selecione `FabricaDeRegras-Setup-x64.exe`. Baixe também `SHA256SUMS.txt`. Se não existir, a distribuição ainda não foi gerada.
2. Em PowerShell, rode `Get-FileHash .\FabricaDeRegras-Setup-x64.exe -Algorithm SHA256` e compare com o hash publicado pelo mantenedor. O hash detecta alterações, mas não substitui assinatura digital ou verificação de procedência.
3. Execute o instalador verificado, leia as opções e conclua. O padrão é `%LOCALAPPDATA%\Programs\FabricaDeRegras`. Não requer privilégios administrativos na instalação padrão. Se o Windows apresentar alertas, verifique a procedência; não desative o antivírus.
4. Abra **Fábrica de Regras** pelo menu Iniciar ou pelo atalho opcional. Não é necessário abrir navegador. A instalação congelada inclui as dependências Python.
5. Para remover, use Configurações → Aplicativos → Aplicativos instalados ou o desinstalador do menu Iniciar. O banco de conhecimento é mantido por padrão.

## Desenvolvimento local (sem instalador)

Python 3.11 x64 recomendado; conexão à internet na instalação das dependências; análise posterior local. Na raiz do projeto, execute `desenvolvimento/INSTALAR_DEPENDENCIAS.bat` e `desenvolvimento/ABRIR_FABRICA.bat`. No Linux, Tk pode precisar de instalação pelo gerenciador de pacotes (`python3-tk` em distribuições Debian/Ubuntu); `python3 -m pip install -r PROGRAMA/requirements-multimodal.txt` em um ambiente virtual, depois `sh desenvolvimento/abrir_fabrica.sh`.

## Primeira análise

- Clique em **Importar e analisar**. Selecione um arquivo ou vários. Use `exemplos/condicionais.txt` para um primeiro teste.
- Para uma tabela de exemplos supervisionados, defina o campo-alvo (padrão `rotulo`). Valores booleanos explícitos: verdadeiro/falso, true/false, sim/não, 1/0; campo vazio representa desconhecido. Dados numéricos e estruturais dependem do formato e das amostras disponíveis.
- O painel mostra JSON de perfil, candidatos e avisos. Não confunda número de candidatos com qualidade. Ausência de regra pode indicar dados insuficientes, inconsistência ou limites do algoritmo.
- **Exportar banco** gera um pacote JSON com análises, identificadores, versões, hashes e candidatos. A exportação não dá autorização automática ao NERAEL. Revise o conteúdo antes de compartilhar.
- **Limpar painel** limpa apenas a exibição, não o banco.

## Formatos e limites

Veja a tabela do README. Grafos usam `nodes`/`edges`; consulte `PROGRAMA/test_evidencia.py` para exemplos exatos. Eventos possuem campos `caso`, `atividade`, `ordem` em logs estruturados; casos inválidos ou ambíguos podem ser excluídos. O código limita arquivos a 64 MiB, imagens a 25 megapixels, amostras acústicas a 10 segundos e vídeo a até 12 quadros. Codecs variam por ambiente. Para arquivos grandes, divida em conjuntos coerentes; dividir eventos sem preservar o identificador de caso pode alterar resultados. A análise em lote não implica fusão semântica entre modalidades.

## Dados e backup

O padrão é `~/.fabrica_regras/regras.sqlite` (no Windows, `%USERPROFILE%\.fabrica_regras\regras.sqlite`). Feche o aplicativo antes de copiar o banco inteiro para backup; para restaurar, feche o programa, preserve uma cópia da base atual e substitua pela cópia desejada. Os arquivos de entrada não são modificados pelo fluxo de análise. A base inclui dados derivados e referências de origem; trate-a como potencialmente sensível.

## Linha de comando do código-fonte

```powershell
cd PROGRAMA
python fabrica.py ../exemplos/condicionais.txt --banco ../teste.sqlite --exportar ../candidatos.json
```

O executável gráfico destina-se à interface; para automação e argumentos de análise, use o código-fonte. O parâmetro interno `--self-test` do executável é reservado à validação do pacote.

## Problemas comuns

- Python/Tk ausente: use o instalador compilado quando disponível, ou instale Python/Tk para desenvolvimento.
- Erro de mídia: verifique formato, codec e tamanho; teste WAV ou PNG simples.
- Erro de importação: confira estrutura e nomes dos campos; leia avisos do painel.
- Download inexistente: consulte o mantenedor; o site não cria o executável automaticamente.
- Banco bloqueado: feche outras instâncias; faça backup antes de qualquer recuperação.

Contato: douglas.cavasso@opet.edu.br.

## MRE 31.2.0 — Central de trabalho e modo aula

Consulte [Guia do beta tester](BETA_TESTER.md). A tela inicial é **Analisar arquivos**: pode importar e trabalhar imediatamente. O cabeçalho possui **Como funciona?** para consultar o guia de uso e **Modo aula** para testar com exemplos. Nenhum desses modos é obrigatório. **Voltar ao programa** restaura a tela anterior, preservando os resultados da sessão. Na análise, arraste o divisor entre a tabela e os detalhes para ajustar o espaço. O laboratório executa oito cenários sintéticos em banco temporário, exibe a expectativa e o resultado real, recebe avaliação manual e exporta relatório próprio. O progresso da sessão deve ser exportado antes de fechar.

## Correção do ícone (31.2.1)

Após compilar e instalar o novo EXE, feche a versão anterior, desafixe o atalho antigo do Python e abra **Fábrica de Regras** pelo menu Iniciar. Confira título, barra de tarefas e minimize/restaure. O BAT é um modo de desenvolvimento quando não existe EXE compilado. A base em `%USERPROFILE%\.fabrica_regras` é preservada.
