# Guia para beta testers — MRE 31.2.0

**Autor do projeto:** Douglas Corrêa Cavasso • **Contato:** douglas.cavasso@opet.edu.br

## Objetivo

Você não precisa saber programar nem ter dados próprios. A Fábrica de Regras é um aplicativo local que procura padrões em informações, transforma alguns desses padrões em hipóteses e registra as evidências. Por exemplo, se muitos sensores com valores altos sinalizam alerta, ela pode propor um limite numérico. Isso não prova que o limite seja correto em todas as circunstâncias. O programa não autoriza automaticamente ações no NERAEL.

## Primeiro acesso

1. Abra a versão instalada `FabricaDeRegras.exe` pelo menu Iniciar. Se estiver usando o código-fonte, use `desenvolvimento/ABRIR_FABRICA.bat` após instalar dependências; o executável nativo precisa ser compilado antes de estar disponível em Releases.
2. Verifique se a tela inicial abre diretamente em **Analisar arquivos**, com o botão **Importar e analisar**, menu lateral e ícone violeta/dourado. Não deve abrir a aula automaticamente. Os botões **Como funciona?** e **Modo aula** ficam no cabeçalho. Na versão instalada, observe também o ícone da barra de tarefas. Caso veja o ícone Python, confirme se abriu pelo executável instalado, não por um atalho antigo do Python. Desafixe o atalho antigo e fixe o aplicativo correto se necessário.
3. Clique em **Modo aula** no cabeçalho. O botão **Como funciona?** abre um guia independente; **Voltar ao programa** retorna à área de trabalho anterior. Use **Salvar dados do exemplo** se quiser conferir o arquivo original ou importá-lo manualmente (a importação manual grava na base real). O laboratório usa dados fictícios gerados localmente e um banco temporário separado; não altera as análises reais.
4. Leia objetivo, cenário e resultado esperado. Clique em **Executar cenário**. Compare a verificação automática e os dados reais exibidos.
5. Escolha **Aprovado pelo tester** ou **Problema encontrado**. Informe o que observou no campo Observação (inclua, se possível, passos de reprodução) e clique em **Registrar**. A avaliação humana é independente da automática. Um erro esperado no cenário de entrada inválida deve ser considerado aprovado se a verificação automática estiver correta.
6. Clique em **Próximo**. Repita até o último cenário. O seletor também permite voltar a qualquer cenário. Reexecutar um cenário substitui o resultado anterior e reinicia sua avaliação manual.
7. Clique em **Salvar relatório** e envie o arquivo JSON ao desenvolvedor por seu canal de contato. O relatório contém resultados sintéticos e suas observações. Não inclua senhas, dados pessoais ou informações confidenciais nas observações. Salve antes de fechar: o progresso do laboratório é mantido na sessão, não é retomado automaticamente após fechar.

## Oito cenários

| Cenário | Resultado esperado |
|---|---|
| Texto | Identifica condição e consequência de uma frase fictícia. |
| Numérico | Descobre limiar de alerta em sensores fictícios, com validação de pelo menos 80% de acurácia balanceada. |
| Grafo | Encontra composição de relações entre pessoas, equipes e projetos. |
| Temporal | Identifica sete casos de resposta e uma violação em pedidos fictícios. |
| Imagem | Mede tamanho e cor; não inventa regra de reconhecimento visual. |
| Áudio | Mede taxa de amostragem e identifica silêncio. |
| Vídeo | Decodifica amostras e mede alteração visual. |
| Entrada inválida | Rejeita JSON incorreto e mantém banco de teste vazio. |

## Teste livre após a aula

Abra **Analisar arquivos** e selecione `exemplos/condicionais.txt`. O campo-alvo padrão `rotulo` só é relevante para dados tabulares com rótulos. Verifique a tabela de resultados, as condições encontradas, o histórico e a biblioteca. Use **Exportar banco** para salvar um pacote JSON e **Limpar painel** para limpar apenas a sessão visual (não apaga o banco). Teste abrir novamente o aplicativo e veja se os registros persistem.

## O que registrar em caso de problema

- Sistema operacional, resolução, escala de tela e versão da fábrica.
- Qual tela, cenário ou botão foi usado; o que esperava e o que aconteceu.
- Mensagem de erro e captura da tela, quando possível, evitando dados privados.
- Se o problema ocorre sempre ou ocasionalmente.

A interface e o laboratório foram testados em ambiente Linux virtual; a confirmação do ícone da barra de tarefas, aparência com escala DPI e instalador em Windows real é tarefa importante da homologação beta. O programa é uma fábrica especializada de regras, não uma IA multimodal semântica completa.
