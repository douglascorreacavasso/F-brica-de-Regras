# MCR-META V3 — motor autônomo de padrões e meta-aprendizado

**Entrega:** implementação **funcional** em Python 3.10+, offline, sem obrigatoriedade de LLM. Baseada na auditoria adversarial V2, com verificações automatizadas e dados reproduzíveis. É uma primeira implementação abrangente do **núcleo**: NÃO é uma solução universal que descobre todas as fórmulas possíveis nem um sistema de aprendizado geral.

## Capacidades realmente implementadas

1. Importação incremental de CSV/TSV, JSONL/NDJSON, JSON aninhado e XLSX/XLSM (XML, sem macros); leitura em fluxo nos formatos suportados. Tabelas, valores numéricos, datas, fórmulas Excel, referências de células e hashes são registrados em SQLite.
2. Proveniência verificável: caminho, SHA-256, campo, célula ou linha e versão da fonte. Ao mudar arquivo, seus dados são reprocessados; arquivos excluídos são removidos; falhas impedem o uso de registros antigos como atuais.
3. Investigação autônoma: detecção de períodos por autocorrelação, tendências persistentes, mudanças de regime, motivos de sequências, padrões de repetição de motivos e similaridade com sementes fornecidas pelo usuário.
4. Cruzamento: regressão de séries do mesmo dataset e séries de outros arquivos com datas iguais (estas marcadas como hipótese), relações algébricas `A+B`, `A-B`, `A*B` e `A/B` em colunas da mesma tabela, e fórmulas de Excel com estrutura semelhante.
5. Padrões fantasmas: hipótese de fator periódico ausente, com amplitude estimada, treinada em uma parte da série e confrontada com dados posteriores. O fator é **sintético**, jamais convertido em observação real.
6. Meta-aprendizado limitado, mas executável: ensaios de receitas de transformações matemáticas em conjuntos sintéticos separados (treino/validação/teste final). Seleção de estratégias promissoras; receitas importadas de mineradores entram como **candidatas** de DSL, não como código executável.
7. GPU opcional: uso efetivo de PyTorch + CUDA para produto vetorial em lote na busca de sequências; fallback NumPy/SciPy para CPU. Uso de RAM/dados persistentes em SQLite, leitura de séries em segmentos.
8. Relatórios: resumo para IA, relatórios Markdown, JSONL detalhado, manifesto de fontes SHA-256, pendências e verificações posteriores.
9. CLI e GUI opcional com Tkinter para selecionar pasta, workspace, sementes e arquivos de mineradores. Operação offline.

## Instalação (Windows 10/11, Linux)

No terminal dentro da pasta extraída:

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Para GPU NVIDIA CUDA: instalar a versão do PyTorch apropriada ao driver/CUDA do seu computador de acordo com as instruções oficiais de PyTorch. A versão CPU funciona sem GPU. A ausência de CUDA não impede a execução.

## Executar com interface gráfica

```bash
python -m mcrmeta.gui
```

Escolha uma pasta com dados, uma pasta **separada** para resultados (workspace) e clique em **Investigar tudo**. Os relatórios ficam em `workspace/runs/RUN_...`.

## Executar no terminal

1. Edite `examples/configuracao.json` para apontar `roots` a uma pasta real. As entradas são lidas em modo não destrutivo.
2. Execute:

```bash
mcr-meta run --config examples/configuracao.json
mcr-meta status --config examples/configuracao.json
```

3. O comando `run` começa por treinar estratégias **se ainda não houver treinamento salvo**, ingere fontes e investiga padrões.
4. Outras opções:

```bash
mcr-meta ingest --config examples/configuracao.json
mcr-meta learn --config examples/configuracao.json
mcr-meta analyze --config examples/configuracao.json
mcr-meta import-knowledge --config examples/configuracao.json --file examples/conhecimento_mineradores.json
mcr-meta verify --run caminho/para/workspace/runs/RUN_...
```

Alternativa sem instalar o pacote: execute `python -m mcrmeta run ...` na raiz deste projeto (com NumPy/SciPy instalados).

## Dados de demonstração, testes e evidências

```bash
python -m mcrmeta.demo examples/dados
mcr-meta run --config examples/configuracao.json
python -m pytest tests -q
```

Para executar o teste de 65 mil linhas e os testes de adulteração da proveniência, instale `pytest` (`pip install pytest`). O ZIP de entrega contém também exemplos de relatórios produzidos na execução real.

## Como introduzir seu padrão que outra IA não encontrou

Edite `examples/sementes.json` no formato:

```json
{"seeds":[{"id":"MINHA_SEQUENCIA","values":[2,5,3,9,4,1,6],"description":"minha observacao","target":null}]}
```

A busca guiada compara janelas **normalizadas**, permitindo mudanças de escala e deslocamento da amplitude. `target` pode restringir para determinado arquivo/campo, mas `null` busca em todos. A busca livre ocorre independentemente da semente.

## Receber regras e receitas de dois mineradores e da Fábrica de Regras

Exemplo `examples/conhecimento_mineradores.json`: três listas independentes: `patterns` (sequências), `recipes` (operações numéricas permitidas) e `rules` (expressões como METADADOS, não executadas). Use `import-knowledge` para importar uma biblioteca. Isso não significa que a mineração de pesos de uma rede neural produza regras internas exatas: saídas dos mineradores são candidatas.

DSL permitida inicialmente: `diff`, `detrend`, `smooth3`, `zscore`. Executar Python arbitrário, macros VBA, scripts de origem desconhecida e fórmulas Excel externas é proibido nesta implementação.

## Escala e recursos

- Os pontos ficam persistidos no **SQLite**; a aplicação não carrega toda a base de uma vez.
- Cada série é examinada em **blocos** de até `max_points_per_series`, com sobreposição para padrões cruzando bordas.
- **CPU/RAM/HD** cooperam. A GPU acelera somente operações vetoriais para as quais há kernel implementado e CUDA disponível; não há uso de CUDA em todas as fases.
- Os orçamentos `max_series`, `max_pairs`, `max_triples`, `max_findings`, `motif_windows`, `limit_seconds` evitam explosão combinatória. O relatório mostra cortes e lacunas.
- O SSD/HD não é memória ilimitada; dados grandes continuam limitados por disco, CPU, tempo e I/O.

## Resultados e classificação

Cada execução gera:

```text
workspace/runs/RUN_.../
  manifesto_fontes.json      # hashes SHA-256 de entradas
  padroes.jsonl              # descobertas, status, fonte e metodo
  fila_pendente.jsonl        # investigacoes faltantes e limites atingidos
  resumo_para_ia.json        # resumo compacto com top 25 achados
  relatorio_humano.md        # explicacoes + limites e pendencias
```

Todos os achados são `observado`, `hipotese` ou `suportado` (passou pelo teste específico implementado). Nenhuma descoberta vira automaticamente `confirmado`. Nem mesmo um holdout garante causalidade ou que não exista falso positivo por múltiplas tentativas.

O verificador `verify` recalcula os hashes dos arquivos e confere a presença das evidências e a consistência dos metadados. Isso verifica **integridade local**, não prova científica universal nem inviolabilidade contra administrador malicioso.

## Pontos ainda não resolvidos — honestidade de engenharia

- Extensão total de Excel complexo: `INDIRECT`, `OFFSET`, referências 3D, pivot tables, macros, fórmulas dinâmicas e referências externas não são avaliadas. Apenas expressão, cache e referências A1 mais simples são extraídas.
- `.xls`, `.xlsb` e Parquet ainda não possuem leitores nesta implementação; converter/usar outro adaptador antes de ingerir.
- JSON grandes em arquivo único têm limite configurável; prefira JSONL para streaming.
- Nem todos os agrupamentos em JSON aninhado são preservados automaticamente como tabelas relacionais; eles preservam caminho estrutural na fonte.
- Não há garantia de identificação do mesmo conceito quando identificadores, entidades e unidades mudam entre arquivos. Relações por tempo sem identidade são hipóteses.
- Séries de tempo irregulares não são automaticamente interpoladas; a periodicidade principal conta **observações**, não necessariamente dias.
- Motivos usam janelas normalizadas e cortes de orçamento; DTW pleno, mineração de todos os subgrafos e busca simbólica universal ainda são trabalhos futuros.
- Correção global rigorosa de múltiplas hipóteses (FDR em busca adaptativa) e inferência causal forte **não** estão disponíveis; `suportado` é propositalmente mais fraco que comprovado.
- Meta-aprendizado só otimiza combinações dentro de uma DSL numérica pequena usando benchmarks sintéticos; não descobre espontaneamente qualquer algoritmo computacional.
- Uso de GPU só é executado quando CUDA/PyTorch real estiver disponível. Os testes realizados neste ambiente verificam o fallback CPU, não a execução CUDA.
- GUI não foi validada em uma sessão de desktop Windows real; a linha de comando e a lógica numérica foram executadas/testadas no ambiente desta entrega.

**O que existe:** um núcleo funcional integrável e extensível, não uma promessa falsa de superinteligência ou de exaustividade matemática.

## Checkpoints, interrupção e retomada

O motor grava `workspace/checkpoint_analysis.json` **após cada série** examinada. Se a análise for interrompida, uma nova execução com o mesmo manifesto de fontes, sementes, estratégias e configuração retoma da próxima série. Mudar a fonte ou a configuração invalida o checkpoint antigo. A fase de cruzamento final pode ser reexecutada, sem a duplicação da fase de séries. Se `limit_seconds` for usado, o motor exporta um relatório parcial com `stats.completed=false` e a próxima execução pode continuar.

O checkpoint não garante retomada dentro de uma operação CUDA interrompida nem durante uma única série gigante; esse trecho é refeito. A ingestão CSV/JSONL usa transações por arquivo, para evitar bases inconsistentes.
