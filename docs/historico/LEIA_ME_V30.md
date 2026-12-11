# Fábrica de Regras MRE 30.0

Evolução incremental de MRE29. Leia também LEIA_ME_V29.md para capacidades anteriores e instalação. Execute INSTALAR_DEPENDENCIAS.bat e ABRIR_FABRICA.bat no Windows (Python 3.10+); no Linux, `sh abrir_fabrica.sh`. O material integral original permanece em ORIGINAL_INTEGRAL.

## Novidades
- `PROGRAMA/descoberta.py`: composição relacional observacional de duas arestas, busca de alcance positivo com orçamento, descoberta de sucessão imediata por caso e limiares numéricos com divisão por valor e acurácia balanceada. Todas as novas hipóteses permanecem candidatas.
- `fabrica.py`: integração da composição com grafos JSON, descoberta de sequência e limiares com registros tabulares, snapshot SQLite consistente na exportação. Interface com versão e descrição atualizadas.
- `test_descoberta.py`: 8 testes adicionais. 47 testes unitários/integração aprovados no conjunto selecionado.
- `bancada_v30.py`: 12 verificadores automatizados por ciclo, incluindo 7 anteriores, com sementes novas. 50.000 ciclos completos, 600.000 verificações, zero falhas observadas. Não são LLMs independentes. Não houve correções intercaladas na rodada final, pois nenhuma falha foi registrada. Duas interrupções por limite da ferramenta, retomadas por checkpoint a cada mil ciclos. Resultados em PROGRAMA/RESULTADOS/bancada_v30.json e testes_v30.txt. O tempo segundos_sessao registra apenas a última sessão, não o total.

## Formatos
Grafo JSON: nodes com id e edges com source,target,type. A composição encontra R(x,y), S(y,z) associados a T(x,z), com pelo menos três pares distintos e cobertura observada >= 80%. Não interpreta ausência de aresta como falsidade. Limite de 20 mil composições e 200 candidatos; análise amostral de até 10 mil arestas. Alcance positivo é função de biblioteca, não consulta exposta na interface.

Registros CSV/JSON/JSONL: campos caso (texto), atividade (texto), ordem (numérica). A sucessão direta é candidata somente quando aparece em pelo menos três casos e >= 80% dos casos que contêm a atividade inicial. Empates de ordem entre atividades excluem o caso; duplicações idênticas não aumentam suporte. Eventos incompletos podem enviesar a sequência; não inferir causalidade nem prescrição obrigatória.

Limiar: campo numérico e alvo booleano (configurável). Pelo menos 12 valores distintos. Separação treino/holdout por valor, deduplicação, mínimo de duas observações de cada classe em cada partição, >= 80% de acurácia balanceada em ambas. Até 32 campos e 64 limiares por campo. Não é validação externa, nem RIPPER completo.

## Pesquisa e decisões
Implementações locais próprias, inspiradas nos princípios abaixo; não há instalação/embutimento integral desses produtos, nem código de terceiros copiado para os módulos novos.
- Popper: https://github.com/logic-and-learning-lab/Popper — indução relacional, limites e recursão.
- Soufflé: https://souffle-lang.github.io/tutorial — relações e alcance recursivo; alcance implementado com fila/visitados, não motor Datalog geral.
- PM4Py: https://processintelligence.solutions/app/pm4py/api/api/pm4py.discovery.html — mineração de eventos; implementação apenas sucessão direta por caso, não Inductive Miner ou redes de Petri.
- RIPPER: https://www.uni-mannheim.de/media/Einrichtungen/dws/Files_Teaching/Data_Mining/FSS2024/DM02-Classification-2-FSS2024.pdf — cobertura sequencial como referência futura; implementado limiar univariado com avaliação balanceada, não cobertura RIPPER.
- Hypothesis: https://hypothesis.readthedocs.io/en/latest/stateful.html — inspiração para invariantes, oráculos e metamorfismo, sem dependência Hypothesis.

## Reproduzir
No diretório PROGRAMA, `python bancada_v30.py --ciclos 50000 --saida RESULTADOS/nova_rodada.json`. Para retomar, use `--retomar` e o mesmo caminho e meta; hash do código precisa coincidir. Para rodar testes, configure PYTHONPATH com ../original_mcr/MCR_META_V3_FUNCIONAL (ou instale a dependência usando o instalador) e execute `python -m unittest test_descoberta test_fabrica_v29 test_motores_v28_1`.

## Limites
Não é um sistema universal de ILP ou causalidade. Semântica multimodal profunda, validação em conjuntos externos e integração operacional com NERAEL ainda pendentes. Windows/GPU não homologados. O resultado da bancada cobre famílias de propriedades, não todas as entradas possíveis. A suíte e a bancada foram rodadas no ambiente local Linux; alteração visual desta versão é apenas textual, sem novo teste visual integral. O banco exporta candidatos sem autorização automática. Não foi feita atualização no GitHub nesta rodada.
