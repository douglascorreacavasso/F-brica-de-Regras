# MCR-META V1 — Motor de Correlações Recursivas, Padrões e Meta-Aprendizado

**Estado:** proposta de arquitetura; os mecanismos descritos **não estão implementados nem validados** neste pacote.

## 1. Objetivo e fronteiras

Criar **um único aplicativo autônomo**, sem dependência obrigatória de LLM, que leia coleções massivas de arquivos, normalize os dados, extraia relações explícitas, procure regularidades em várias representações e escalas, descubra padrões aninhados, proponha hipóteses de variáveis não observadas, compare abordagens de investigação e aprenda a escolher ou gerar estratégias melhores. O produto principal é **conhecimento rastreável e testável**, não um texto convincente.

O motor deve aceitar (a) dados brutos, (b) padrões já descobertos pelo usuário ou por outros sistemas e (c) resultados/receitas produzidos por dois mineradores existentes e pela Fábrica de Regras. Tudo isso pode **direcionar a prioridade de busca**, mas **não obriga o motor a confirmar uma hipótese** nem proíbe descoberta livre.

### Não prometer

- Não existe busca exaustiva por **todas** as fórmulas/programas possíveis: o espaço de hipóteses é ilimitado. Usar gramáticas de operadores, estratégias de exploração e orçamento computacional configurável.
- Não existe memória ou espaço em disco literalmente infinito: o projeto elimina a dependência da janela de contexto de um LLM, mas continua limitado por RAM, VRAM, SSD/HD, energia e tempo.
- Correlação, similaridade e ajuste de uma variável oculta não demonstram causalidade. Descobertas devem incluir evidências, ressalvas e testes em dados não utilizados na busca.
- Pesos de modelos neurais não podem, em geral, ser convertidos automaticamente em uma lista completa e exata de regras e fórmulas explícitas. Saídas de mineradores devem indicar se são estruturas extraídas, comportamentos medidos ou hipóteses reconstruídas.

## 2. Unidade de implantação

**Um programa** (`mcr-meta`) com componentes internos de biblioteca e filas de trabalho, não uma multidão de agentes. Pode executar múltiplas tarefas em paralelo, sem implicar múltiplos cérebros. Interfaces:

- CLI: `mcr-meta analisar --projeto caminho/config.json`
- Interface local: selecionar pastas, adicionar padrões-semente, escolher intensidade de análise, acompanhar descoberta, inspecionar evidências e exportar relatórios.
- API local (futura): integração com Claude, sistema cognitivo, mineradores, Fábrica de Regras e outras ferramentas por contratos de dados versionados.

Prioridade: **funcionar offline** para arquivos locais; conexões externas opcionais e expressamente configuradas. Não executar macros, fórmulas de arquivo como código arbitrário ou programas desconhecidos durante a importação.

## 3. Fluxo completo

```text
Pasta(s) de dados ──> Inventário + hashes + metadados
                         |
Padrões-semente ──> Validação / referenciamento ──┐
Mineradores ───────> Candidatos + proveniência ───┤
Fábrica de Regras -> Regras / receitas existentes ┤
                         v                        v
              Parser Excel/JSON/CSV/Parquet -> modelo tipado comum
                         |
          Grafo de dependências + séries + índices por período
                         |
           [busca livre] <------> [busca guiada por sementes]
                         |
  transformações / associações / motivos / sequências / grupos
                         |
          meta-padrões / padrões de padrões / recursão
                         |
         hipóteses latentes ('fantasmas') + simulações
                         |
            validação / testes / falsificação
                         |
             avaliação de métodos de busca
                         |
         atualização da política de meta-aprendizado
                         |
       resultados com evidências + memória incremental
                         |
      resumo curto IA | relatório completo | dados auditáveis
```

## 4. Importação e representação universal

### 4.1 Excel

- Descobrir arquivos `.xlsx`, `.xlsm` (macros nunca executadas), e opcionalmente `.xls`, `.xlsb` via leitores específicos.
- Inventariar planilhas, tabelas, cabeçalhos, intervalos nomeados, formatos de célula, fórmulas, datas, campos ocultos (com configuração) e vínculos externos.
- Ler **expressão da fórmula** e **valor armazenado em cache** separadamente. Um cache ausente/desatualizado deve aparecer como `desconhecido`, e não como valor calculado garantido.
- Extrair referências de células e intervalos e montar o **grafo de dependência de fórmulas**: origem -> cálculo -> destino. Resolver referências entre abas e arquivos quando houver provas suficientes.
- Não tentar executar automaticamente VBA, macros, add-ins e funções externas. Um avaliador independente e restrito pode interpretar fórmulas suportadas; funções não suportadas ficam explicitamente pendentes.
- Preservar origem exata, por exemplo `arquivo.xlsx#Planilha2!D14`, fórmula textual, valor, unidade inferida, precisão, erro e versão do arquivo.

### 4.2 JSON / JSONL

- Identificar objetos, arrays, chaves aninhadas, estruturas repetitivas e sequências de eventos.
- Inferir esquema **sem achatar indiscriminadamente**: manter relações pai-filho e offsets/caminhos JSONPath.
- Separar contagem, índices, timestamps, IDs, campos categóricos, objetos, vetores e valores escalares.
- Suportar JSONL em fluxo, para não carregar arquivos inteiros na RAM.

### 4.3 CSV / Parquet / logs

- CSV: detecção de separador, decimal, cabeçalho, codificação, valores ausentes, formatos temporais.
- Parquet: leitura em colunas e lotes; bom formato intermediário recomendado.
- Logs: parser configurável de timestamp, eventos e atributos; se não houver um parser, manter o registro bruto com referência à linha.

### 4.4 Normalização

- Tipos canônicos: `inteiro`, `decimal`, `data/hora`, `duração`, `intervalo`, `categoria`, `texto`, `vetor`, `matriz`, `expressão`, `evento`, `objeto`.
- Definir timezone, calendário, precisão, moeda, unidade física, separadores decimais e política de nulos. **Nunca** converter unidades ou fusos silenciosamente.
- Identificar chaves de cruzamento (IDs explícitos; candidatos semânticos e estatísticos com escore). Guardar alternativas conflitantes, não unir tabelas irreversivelmente.
- Distinguir dado observado, cálculo existente, cálculo reconstruído, hipótese e dado sintético.
- Conteúdo de uma célula é dado, **não instrução para o motor**.

### 4.5 Rastreabilidade / proveniência

Cada átomo extraído ou calculado precisa de `source_id`, hash/versão, referência local, transformação, instante de processamento e dependências. Se uma fonte mudar, identificar apenas as derivações afetadas.

## 5. Modelo interno: grafo temporal de conhecimento matemático

Tipos de nó: `Source`, `Table`, `Field`, `Cell`, `Formula`, `Series`, `Event`, `Period`, `Feature`, `Pattern`, `PatternGroup`, `Hypothesis`, `LatentVariable`, `Strategy`, `Experiment`, `Evidence`, `Finding`, `Run`.

Tipos de aresta (tipados e com prova): `DEPENDS_ON`, `DERIVED_FROM`, `CO_OCCURS_WITH`, `PRECEDES`, `SIMILAR_TO`, `TRANSFORMED_TO`, `PART_OF`, `INSTANCE_OF`, `CONTRADICTS`, `SUPPORTS`, `TESTED_BY`, `GENERATED_BY`, `EXPLAINS_CANDIDATELY`.

Padrões podem ser **nós de padrões** e também **participar de outros padrões**, em qualquer nível de profundidade. Guardar as relações de composição e os períodos em que cada ocorrência foi encontrada.

**Proibição epistemológica interna:** `SIMILAR_TO` não vira automaticamente `SAME_AS`; `CO_OCCURS_WITH` não vira `CAUSES`; `EXPLAINS_CANDIDATELY` não vira `PROVEN`.

## 6. Motor de descoberta livre: famílias de investigação

A busca deve trabalhar sobre as mesmas informações em múltiplas representações.

| Família | Operações candidatas | Descobertas esperadas |
|---|---|---|
| Aritmética/algébrica | soma, diferença, produto, divisão segura, potência limitada, razão, diferenças finitas, normalização | invariantes, proporcionalidades, identidades aproximadas |
| Estatística | distribuição, quantis, regressão, associações, correlações parciais, testes de permutação | relações diretas e indiretas, regimes, anomalias |
| Tempo | lags, leads exploratórios sem vazamento, autocorrelação, sazonalidade, espectro, change points | periodicidade, atraso, ciclos, mudanças de regime |
| Sequências | n-gramas de eventos, mineração sequencial, edit distance, alinhamento, DTW | subsequências recorrentes com pequenas alterações |
| Motivos (motifs) | matrix profile, janelas multiescala, padrões normalizados/derivativos | repetições em períodos e amplitudes diferentes |
| Grafos | caminhos, comunidades, motivos de subgrafos, caminhos temporais | relações de ordem superior e dependências cruzadas |
| Formulas | parsing AST, normalização simbólica, equivalência, busca de variáveis comuns, composição | fórmulas iguais sob nomes/ordens diferentes, cadeias de cálculo |
| Programas/regras | sequências de operadores, precondições, saídas, custos, composição, contraexemplos | métodos transferíveis e novas estratégias |

Toda descoberta deve ser submetida a **baselines simples** e a testes que controlem o volume de hipóteses exploradas (ex.: validação temporal fora da amostra, correção de múltiplas comparações, nulos por permutação adequados à estrutura temporal). Para séries temporais, embaralhar livremente pontos frequentemente destrói a dependência; utilizar nulos apropriados, como embaralhamento por blocos, quando cabível.

### 6.1 Descoberta automática de períodos

Sem receber datas pré-definidas, examinar regularidade de amostragem, sazonalidade, mudanças de regime, bordas de eventos, ciclos, janelas móveis e agrupamentos temporais. Criar intervalos candidatos e comparar o mesmo padrão sob durações, atrasos, alinhamentos, fases e escalas diferentes. Dados irregulares exigem métodos adequados: não fingir frequência constante.

### 6.2 Busca recursiva e agrupamentos

1. Encontrar padrões locais P1..Pn com evidências.
2. Normalizar e classificar invariantes e transformações permitidas.
3. Agrupar padrões relacionados por composição e contexto temporal.
4. Procurar padrões das **ocorrências e das relações** desses grupos.
5. Comparar meta-padrões com os demais dados e outros grupos.
6. Ao achar nova transformação útil, reabrir buscas antigas afetadas.
7. Parar por critério de estagnação, prova insuficiente, limite operacional ou orçamento; manter fila de hipóteses não investigadas.

Usar grafo de proveniência e deduplicação para evitar redescobrir o mesmo padrão com nomes diferentes. Sem isso, a busca recursiva cresce explosivamente.

## 7. Modo guiado: pistas sem determinar as respostas

Aceitar padrões-semente via arquivo JSON, seleção de células/intervalos, séries, fórmulas, expressões e padrões extraídos por outro programa. Cada semente é um objeto com exemplos positivos, eventualmente negativos, fonte, transformação admitida, intervalo conhecido e estado de comprovação.

As sementes ajustam a **prioridade de investigação**; não fixam resultado e não tornam uma hipótese verdadeira. Preservar parte dos recursos para descoberta livre, inclusive fora das variáveis relacionadas à semente.

Buscar: ocorrência idêntica, variáveis renomeadas, escalas de amplitude, mudanças de sinal, normalização, alongamento/contração temporal, inversões quando semanticamente cabíveis, janelas incompletas, sequências com ruído, combinações de subpadrões e transformações de fórmula.

Se não encontrar ocorrência, responder `NAO_LOCALIZADO_NAS_BUSCAS_REALIZADAS`, incluindo **o espaço que foi efetivamente pesquisado**, nunca `NAO_EXISTE`.

## 8. Hipóteses fantasmas / variáveis latentes

Definição: uma regularidade inexplicada pelos dados presentes que poderia ser descrita por um fator ausente. O motor deve:

1. Registrar a relação inicialmente observada e seu resíduo/erro.
2. Tentar explicar por variáveis já existentes, mudanças de regime, erros de importação e hipóteses simples.
3. Propor **candidatos latentes** apenas se trouxerem ganho verificável.
4. Gerar valores fictícios para **simulação**, marcados como `synthetic=true`, nunca misturados aos observados.
5. Penalizar hipóteses com graus de liberdade excessivos, evitando ajustar um parâmetro novo para cada linha.
6. Formular consequências que distingam a hipótese de alternativas.
7. Validar com intervalos, fontes ou medições **não utilizados** para construir o fator.
8. Emitir `HIPOTESE_NAO_COMPROVADA`, `SUPORTADA_FORA_DA_AMOSTRA` ou `REFUTADA`; somente promover a fato conforme critérios declarados.

Métodos candidatos: fatoração de matriz, PCA/ICA quando cabíveis, modelos de estado, estados ocultos, equações simbólicas com termos latentes sob restrições, imputação probabilística, busca de variáveis omitidas e análise de resíduos. Uma hipótese latente pode continuar matematicamente **não identificável** com os dados disponíveis: registrar essa condição.

## 9. Meta-aprendizado: aprender a aprender

### 9.1 O que o sistema aprende

Não apenas `padrão X`, mas `(perfil do problema -> plano de investigação -> ganho comprovado -> custo -> falhas)`. Exemplos:

- Em séries irregulares e ruidosas, quais tratamentos de amostragem permitem descobrir motivos sem produzir falsos ciclos?
- Quando começar por diferenciar valores? Quando alinhar temporalmente antes de comparar?
- Quando uma busca profunda por fatores latentes merece recursos adicionais?
- Que combinação de operadores revela padrões que métodos isolados não encontram?

### 9.2 Registro de estratégias

Cada estratégia possui ID e versão imutáveis, gramática/operadores, domínio de aplicação **observado** (não obrigatório), parâmetros, recursos requeridos, métrica de custo, resultados de validação, falhas e rollback. Receitas de outros mineradores entram como **candidatas**, não como autoridades.

### 9.3 Seleção e evolução

- Começar com estratégias de referência simples.
- Escolher exploração/explotação por *contextual bandits* ou busca bayesiana com características mensuradas do conjunto de dados.
- Gerar variantes por composição, mudanças de ordem, parâmetros e operadores de uma **DSL controlada**, não por execução irrestrita de código encontrado nos arquivos.
- Validar em conjuntos inéditos e conjuntos adversariais. A política deve ter mecanismos anti-overfitting.
- Promover estratégia apenas após ganho de qualidade **ou** eficiência estatisticamente justificável. Versionar resultados e preservar anterior para rollback.
- Registrar descobertas contraintuitivas e estratégias que falharam, para evitar repetir experimentos caros.

Exemplo de recompensa orientativa (pesos configuráveis, sem valores universais):

`recompensa = ganho_de_validacao - penalidade_falso_positivo - custo_de_computacao - penalidade_complexidade - instabilidade_temporal`

**Autonomia inicial recomendada:** criar/testar/promover **receitas em DSL em sandbox**; não reescrever automaticamente o executável principal ou acessar arquivos fora do projeto. Expansão para código nativo exige outro ciclo de segurança e testes.

## 10. Escore e comparação de hipóteses

Não reduzir a descoberta a Pearson. Cada candidato armazena um **vetor de métricas**, com:

- `support`: quantidade de ocorrências independentes;
- `strength`: tamanho da relação/efeito;
- `oos_gain`: melhora preditiva em períodos excluídos da descoberta;
- `stability`: robustez a mudanças de janela, amostragem e ruído;
- `specificity`: relação comparada a bases aleatórias/nulas adequadas;
- `complexity`: descrição mínima aproximada de regra e exceções;
- `cost`: CPU-segundo, GPU-segundo, bytes lidos e memória de pico;
- `novelty`: ganho em relação ao inventário de padrões já conhecidos;
- `provenance_quality`: qualidade das fontes;
- `uncertainty`: limites e intervalos.

Usar ordenação multiobjetivo/Pareto ou função de utilidade explícita, com log dos pesos. **Um escore alto não substitui evidência nem transforma uma hipótese em verdade.**

## 11. Modelo físico de execução: GPU, CPU, RAM, disco

### Disco: armazenamento permanente e processamento externo

- Dados brutos somente leitura; catálogo de hashes e metadados.
- Armazenamento analítico colunar em **Parquet**, com consultas **DuckDB** como referência inicial.
- Banco de metadados e jobs, índice de proveniência, arquivos de checkpoint e índices por série/período.
- Streaming por lotes, particionamento por dataset, timestamp e família de cálculo.

### RAM

- Cache quente de índices, janelas, matrizes pequenas, séries frequentes e grafos locais.
- Limites de memória definidos por configuração; despejo para disco e recarga incremental.

### CPU

- Parsing, junções exatas, AST de fórmulas, estruturas heterogêneas, grafos esparsos, coordenação, validação e tarefas cuja GPU não ajuda.

### GPU/CUDA

- Acelerar lotes matriciais, correlação cruzada densa, janelas vetorizadas, distâncias em batch, modelos numéricos e embeddings opcionais sem LLM.
- Executar **somente** se GPU Nvidia, driver e bibliotecas compatíveis estiverem disponíveis. Camada abstrata com fallback CPU.
- Particionar batches conforme VRAM; transferências RAM↔VRAM podem ser mais caras que o cálculo. Medir, não assumir ganho.
- A meta de utilizar intensamente a GPU deve respeitar limite térmico, alimentação, estabilidade, exclusão de tarefas concorrentes e integridade dos dados.

**Atenção:** 8 ou 12 GB de VRAM não são uma janela de contexto ilimitada; o sistema ganha escala pelo fluxo em lotes, índices persistentes, algoritmos incrementais e consultas externas.

## 12. Saídas separadas: humano, IA e máquina

Cada investigação produz uma pasta versionada:

```text
runs/2026-...-id/
  resumo_ia.json             # poucas descobertas, justificativas e ponteiros
  resumo_humano.md           # linguagem objetiva, exemplos e próximos testes
  descobertas.jsonl          # todos os achados e estados
  padroes.parquet            # ocorrências e estatísticas em forma tabular
  hipoteses.jsonl            # fantasmas, simulações, refutações
  estrategias.jsonl          # métodos testados, custos, resultados
  grafo_relacoes.parquet     # arestas e dependências com evidência
  evidencias/                # trechos derivados, tabelas, gráficos sob demanda
  manifesto.json             # hashes, versões, config, tempo, hardware, erros
  checkpoints/               # estado retomável
```

### Relatório resumido para uma IA

Limitar por número de descobertas (top K) e orçamento de caracteres configurável. Para cada achado: título, status, evidência mínima, localização exata, fórmula/transformação, intervalo, força, generalização, contraprovas, fontes, próximos testes e ID para recuperar detalhes. **Não colar milhões de linhas no contexto do LLM**: ele consulta resultados pontuais por ID e segue ligações sob demanda.

### Relatório para usuário

Informar: dados importados, limites reais, 5–20 descobertas mais importantes, relação entre grupos de padrões, padrões-semente confirmados/contestados/não encontrados, hipóteses fantasmas, novas estratégias aprendidas, tempo/recursos e buscas ainda pendentes. Um resumo curto e um apêndice técnico podem coexistir sem omitir evidências.

## 13. Interfaces e contratos

- `DatasetSource`: identificador, URI/caminho, formato, hash, permissões, esquema, timezone, unidade.
- `PatternSeed`: padrão fornecido, exemplos, intervalo, evidência, prioridade de busca, proveniência.
- `PatternFinding`: relação matemática, instâncias, transformações, métricas, contraexemplos, classificação e prova.
- `StrategyRecipe`: operadores permitidos, ordem, pré-condições, parâmetros, testes, versão, recursos e métricas.
- `InvestigationJob`: datasets, candidatos, modo livre/guiado, orçamento, filas, checkpoints, condições de parada.

Exemplos JSON em `contratos/` e `exemplos/`. Os formatos são **propostas iniciais**, ainda sujeitos a evolução e testes de compatibilidade.

## 14. Atualização incremental, consistência e continuidade

1. Hash de origem detecta mudança.
2. Identificar planilhas/partições/células alteradas quando possível.
3. Invalidar somente nós derivados atingidos pelo grafo de dependências.
4. Reexecutar filas afetadas, preservando o resto.
5. Manter IDs estáveis para comparar achados entre execuções.
6. Suportar retomada após interrupção (checkpoint antes de promover descoberta).
7. Nunca sobrescrever origem; usar armazenamento append-only/versão para resultados.
8. Exibir o que mudou desde a investigação anterior.

## 15. Interface do operador

Na versão inicial, uma tela simples:

- Selecionar pasta(s) e incluir/excluir formatos.
- Importar biblioteca de padrões descobertos e padrões-semente.
- Escolher modo `livre`, `guiado`, `ambos`; peso para exploração livre; orçamento e profundidade máximos **operacionais**, não conceituais.
- Prever espaço em disco, estimar RAM/VRAM e advertir sobre fontes ilegíveis.
- Iniciar, pausar, retomar e cancelar com persistência.
- Visualizar fila de experimentos, resultados por período, genealogia de padrões, hipóteses e evidências.
- Exportar pacote curto para IA e relatório técnico completo.

### Comandos previstos

```bash
mcr-meta indexar --root "D:/PROJETOS/MEGA/DADOS"
mcr-meta analisar --config "projeto.json"
mcr-meta sementes importar --file "padroes_semente.json"
mcr-meta retomar --run "RUN_ID"
mcr-meta explicar --finding "FINDING_ID" --format md
mcr-meta exportar --run "RUN_ID" --profile ia
```

São interfaces planejadas, **não comandos disponíveis neste pacote**.

## 16. Pilha tecnológica proposta

- Orquestração: Python 3.12+ (prototipagem), tipagem forte de contratos e profiling; mover kernels comprovadamente críticos para C++/Rust/Numba depois de medir gargalos.
- Leitura Excel: `openpyxl` para `.xlsx`/`.xlsm` em modo seguro; leitores alternativos para `.xls`/`.xlsb`.
- Tabelas: `DuckDB` + `PyArrow/Parquet`; `Polars` opcional para pipelines colunares.
- Matemática CPU: `NumPy`, `SciPy`, `scikit-learn`, `statsmodels` (conforme necessidade).
- Tempo: `STUMPY`/matrix-profile, `ruptures` para change points, DTW/FFT via bibliotecas validadas ou implementações próprias testadas.
- GPU: `CuPy` ou `PyTorch`/kernels `Numba` compatíveis; fallback CPU obrigatório.
- Recursão/grafos: grafo de metadados tipado e índice persistente; usar `networkx` apenas em subgrafos de dimensão administrável.
- Autoajuste: políticas de bandits + busca de parâmetros; geração de estratégias em DSL tipada e execução contida.
- Relatórios: templates determinísticos a partir de achados estruturados; sem depender de modelo de linguagem.

## 17. Plano de implantação em etapas, sem entregar ilusão de capacidade pronta

### Etapa 0 — Diagnóstico dos dados reais

Selecionar amostra representativa de Excel/JSON, preservar originais, medir formatos/volumes e configurar hardware. Registrar limitações de fórmula Excel e de timestamp.

### Etapa 1 — Fundação verificável

Importador, hashes, tipagem, normalização, armazenamento colunar e grafo de fórmulas. Critério: rastrear qualquer valor derivado até a origem e detectar mudanças com teste automatizado.

### Etapa 2 — Padrões temporais e cruzados

Janelas multiescala, equivalência por transformações, algoritmos de motif, associação, sequências e validação fora da amostra. Critério: recuperar padrões plantados e rejeitar armadilhas em dados sintéticos e reais anotados.

### Etapa 3 — Padrões-semente, hipóteses e fantasmas

Importar biblioteca do usuário, busca guiada + livre e testes de hipóteses latentes. Critério: detectar reaparições disfarçadas **sem** promover artificialmente variáveis inventadas a fato.

### Etapa 4 — Meta-aprendizado

Registrar estratégias, comparar eficiência, aprender política de seleção, recombinar DSL e testar transferência entre datasets. Critério: melhora estatística em séries **inéditas**, sem perder resultado nos testes de regressão.

### Etapa 5 — Escala e integração

CUDA seletivo, streaming, spill-to-disk, checkpoint, retomada, atualização incremental, pacote IA e contratos para mineradores/Fábrica. Critério: trabalhar com dados maiores que RAM em jobs reproduzíveis e manter integridade após interrupção.

**A promoção entre etapas depende dos testes.** Se etapa anterior falhar, não cobrir com mais módulos.

## 18. Protocolo de testes obrigatório

Consultar `TESTES_PLANO_VALIDACAO.md`. Amostras devem conter fatos plantados e hipótese nula (sem padrão), resultados inesperados, cálculos errados, períodos deformados, variáveis faltantes, padrões aninhados, dependências ocultas, junções falsas, conflitos entre arquivos e dados inéditos. A saída deve diferenciar `CONFIRMADO`, `SUPORTADO`, `HIPOTESE`, `REFUTADO` e `NAO_LOCALIZADO`.

## 19. O princípio orientador

A máquina não deve **forçar** uma explicação para todo conjunto de dados. Sua finalidade é reduzir a incerteza investigando hipóteses, produzir provas reproduzíveis, descobrir métodos de investigação que generalizam e informar claramente o que ainda não foi possível determinar.
