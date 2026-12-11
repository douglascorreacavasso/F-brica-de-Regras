# Roteiro de validação do MCR-META V3

Executar sempre `python -m pytest tests -q` após alterações. Testar `python -m mcrmeta run --config ...` no mesmo commit.

## Comportamentos cobertos por testes executáveis

- CSV, JSON, JSONL, XLSX; fórmulas em cache e referências; contagem de valores no SQLite.
- Idempotência e reimportação incremental quando arquivos mudam.
- Erros de parsing não deixam fontes antigas ativas.
- Fontes removidas deixam de existir na base ativa.
- Arquivos em links simbólicos não são atravessados.
- Descoberta de periodicidade, sementes, fórmulas, relações de soma e hipóteses latentes sintéticas.
- Metadados do minerador importados, mas sem execução de expressões arbitrárias.
- Padrões conhecidos do usuário não bloqueiam descoberta livre.
- Holdout separado na seleção de receitas e DSL com lista de operações permitidas.
- Cross-file por ordinal é rejeitado sem alinhamento.
- Gate de evidência reprova fonte ausente ou modificada após emissão.
- Leitura em fluxo de 65 mil linhas, 130 mil valores persistidos.

## Ensaios adicionais recomendados em produção

1. Ficheiros XLSX reais com várias abas, nomes definidos, fórmulas regionais e formato 1904.
2. Bases JSONL acima do tamanho da RAM, throughput e latência com checkpoints.
3. Séries reais anotadas com padrões ocultos, negativos plausíveis e dados de validação de outras datas.
4. Trilha de falsos positivos após milhões de tentativas e correção de múltiplos testes.
5. GPU CUDA real: perfis Nsight/PyTorch, velocidades, VRAM máxima, comparação CPU, fallback OOM.
6. Casos de interação de mais de três fontes que compartilhem identidade real, não apenas data.
7. Interrupção por queda de energia, rollback/atomização, proteção de disco cheio e recuperação.
8. Mutação/recombinação evolutiva de receitas em sandbox com provas de generalização.
9. Diferentes locale e timezone; ausência de interpolação silenciosa de datas.
10. Planilhas `.xls`/`.xlsb`, Parquet, objetos aninhados complexos.

**Não declarar implementação '100% universal' com base na suíte atual.**
