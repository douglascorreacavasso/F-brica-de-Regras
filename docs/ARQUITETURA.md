# Arquitetura técnica

| Módulo | Papel |
|---|---|
| `PROGRAMA/fabrica.py` | Identificação por extensão, perfis, descoberta, persistência e CLI |
| `PROGRAMA/interface.py` | Tk, fila de resultados, worker local, importação e exportação |
| `PROGRAMA/desktop.py` | Entrada gráfica empacotada e smoke test isolado |
| `PROGRAMA/mre.py` | Regras proposicionais, indução, avaliação e governança |
| `PROGRAMA/descoberta.py` | Composição relacional, alcance, sucessões e limiares |
| `PROGRAMA/evidencia.py` | Integridade de grafos, evidência de mundo aberto e restrições temporais |
| `PROGRAMA/mfo.py`, `mrc.py`, `meta.py`, `mcr_melhorias.py` | Motores históricos e integração de conhecimento; funções de biblioteca |
| `original_mcr/` | Componente recuperado para regressão e compatibilidade |

O banco SQLite mantém tabelas `analises` e `regras`, com chaves, versões e hashes. A exportação usa `nerael.rules.candidates/1`, contendo `analises`, `regras` e `autorizacao_automatica: false`. O consumidor precisa validar esquema, evidências, versões e autoridade antes de incorporar conhecimento. Não existe sincronização direta com a memória NERAEL nesta versão.

A lógica de quatro valores distingue informação confirmada, refutada, contraditória e desconhecida. O módulo temporal mede resposta e precedência por caso ativado; evita considerar satisfação vazia como evidência. Wilson é uma métrica descritiva, não uma garantia de generalização. Os candidatos numéricos e relacionais são heurísticos. As fontes de pesquisa e limites de cada técnica estão em [histórico MRE31](historico/LEIA_ME_V31.md).

### Restrições e evolução

Limites de processamento protegem a máquina, mas não comprovam janela máxima de RAM ou desempenho em todas as entradas. A versão não exige GPU. A meta de memória controlada e o cruzamento multimodal semântico ainda são trabalhos futuros. Preserve os motores existentes e adicione regressões para cada defeito corrigido. A organização de distribuição não muda o hash dos motores utilizados na bancada anterior.
