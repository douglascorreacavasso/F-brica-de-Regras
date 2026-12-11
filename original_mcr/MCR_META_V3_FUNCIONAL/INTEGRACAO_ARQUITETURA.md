# Arquitetura de software e integração MCR-META V3

## Um programa, não uma constelação de agentes

- `mcrmeta/ingest.py`: descoberta de arquivos, parsers, proveniência.
- `mcrmeta/database.py`: SQLite e índices persistentes.
- `mcrmeta/formulas.py`: referências e assinatura de estrutura de fórmulas Excel.
- `mcrmeta/signals.py`: detectores de tempo, motivos, álgebra e hipóteses latentes.
- `mcrmeta/accelerator.py`: kernel vetorial CUDA opcional, com fallback CPU.
- `mcrmeta/knowledge.py`: sementes e receitas recebidas dos dois mineradores e da Fábrica de Regras.
- `mcrmeta/meta.py`: DSL restrita e avaliação de receitas em treino/validação/holdout.
- `mcrmeta/discover.py`: execução de descoberta livre + guiada sem exigir LLM.
- `mcrmeta/evidence.py`: gate local de integridade de proveniência.
- `mcrmeta/report.py`: JSON para IA, Markdown humano e rastreio.
- `mcrmeta/cli.py`: interface por linha de comando; `gui.py`: interface Tk opcional.

## Modelo de dados

O SQLite mantém `sources`, `datasets`, `series`, `points`, `formulas`, `relations`, `runs`, `strategies` e `external_knowledge`.

Identidades: `source -> dataset -> series -> point`. A fonte tem hash SHA-256; cada ponto tem referência a linha e campo. Fórmulas Excel têm dependências A1 quando extraíveis; referências irresolúveis não são executadas.

## Fluxo do meta-aprendizado

1. Recebe receitas DSL (`ops`) dos mineradores: hipóteses sem autoridade.
2. Testa um conjunto fixo de operações previamente implementadas e receitas importadas.
3. Usa dados sintéticos diferentes para desenvolvimento, validação e teste final.
4. Seleciona o melhor método pela validação, sem consultar o holdout na seleção.
5. Guarda a definição e resultados; `discover` prioriza as receitas com melhor avaliação.
6. Não promove descoberta numérica a verdade apenas porque sua própria estratégia a encontrou.

## Formato de entrada de padrões e regras

```json
{
 "schema":"mcrmeta.knowledge.v1",
 "patterns":[{"id":"P1","values":[1,3,2,5,4]}],
 "recipes":[{"id":"R1","ops":["diff","detrend"]}],
 "rules":[{"id":"F1","expression":"delta = atual - anterior"}]
}
```

`rules` são apenas registradas como texto neste estágio. `recipes` são expressões de operadores do motor, não código Python. Não há permissão para execução de arquivos oriundos dos modelos minerados.

## Saída de descoberta para Claude/NERAEL

`resumo_para_ia.json` carrega:

- ID da execução e hash do manifesto de fontes;
- número de arquivos e séries processados, duração e limites;
- principais padrões em `top_findings` com IDs estáveis, tipo, status, método, detalhes e fontes;
- `next_steps` descreve buscas pendentes ou limites;
- referência ao arquivo `padroes.jsonl` para consulta detalhada.

O arquivo completo contém os locators `sheet!row`/`line` ou caminho JSON e amostras representativas, mais o identificador do método.

## Riscos de engenharia tratados

- Conclusões sem prova são candidatas. Integridade do SHA verificada novamente após descoberta.
- Não executar arquivos/código/fórmulas do corpus em análise; respeitar limites de tamanho e `zip bomb`.
- Treinamento não consulta o holdout na seleção de receitas.
- Cruzamentos por número de linha entre **arquivos diferentes** são proibidos; apenas chave temporal explícita é usada, ainda com status hipótese.
- Registros de fonte removida ou falha de reimportação não podem entrar nas análises atuais.
- Janelas de série longas são segmentadas com sobreposição. Cobertura e limites permanecem visíveis.
- Exige testes futuros em datasets reais anotados e CUDA no equipamento final.

## Extensões prioritárias

1. Análise simbólica de fórmulas com equivalência algébrica exata (parser/AST completo).
2. Parquet/DuckDB para datasets muito grandes e execução vetorizada SQL por blocos.
3. Matrix Profile/DTW de alto desempenho com controle estatístico global de hipóteses.
4. Detecção de intervalos temporais irregulares e de ciclos multiescala aninhados.
5. Geração de novas DSLs numéricas com busca de gramática + validação em dados inéditos.
6. API HTTP local com autenticação e consulta paginada de evidências, se realmente necessária.
7. Aprendizado de política baseado em benchmarks reais e problemas com rótulos conhecidos.
