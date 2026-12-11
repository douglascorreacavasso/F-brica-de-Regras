# MCR-META V3 — Execucao RUN_20261111T025253Z_96e681

## Resumo
- Fontes: 4; series selecionadas: 14/14
- Segmentos examinados: 14; pontos processados nas janelas: 1534
- Descobertas candidatas: 45; tempo: 2.279 s
- Aceleracao: NumPy CPU
- Categorias: {'tendencia': 9, 'periodicidade': 4, 'motivo': 10, 'meta_padrao': 2, 'relacao': 12, 'variavel_fantasma': 1, 'identidade_algebrica': 6, 'formula_estrutura': 1}

## Descobertas principais (com fontes auditaveis)

### F-d3768573685f26a0: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / counter: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`

### F-8eb85425795f61be: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / special: recorrencia de 9 observacoes
- Estado: **suportado**; metodo: `autocorrelacao_detrendida_train_holdout`
- Resultados: `{"period": {"period": 9, "train_corr": 1.0, "holdout_corr": 1.0, "score": 1.0, "n_train": 108, "n_holdout": 72}, "recipe": "identidade", "temporal": {"time_regular": true, "step_days": 1, "period_unit": "dias"}, "note": "Nao implica causa; janela teste nao escolheu periodo"}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`

### F-74848957e88b0200: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / special: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 4, "anchor": 0, "score": 1.0, "occurrences": [{"start": 0, "score": 1.0}, {"start": 9, "score": 1.0}, {"start": 18, "score": 1.0}, {"start": 27, "score": 1.0}, {"start": 36, "score": 1.0}, {"start": 54, "score": 1.0}, {"start": 63, "score": 1.0}, {"start": 72, "score": 1.0}, {"start": 81, "score": 1.0}, {"start": 90, "score": 1.0}, {"start": 162, "score": 1.0}, {"start": 171, "score": 1.0}], "original_rows": [0, 9, 18, 27, 36, 54, 63, 72, 81, 90, 162, 171]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`

### F-522d7043d28e73f4: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / special: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 6, "anchor": 0, "score": 1.0, "occurrences": [{"start": 0, "score": 1.0}, {"start": 9, "score": 1.0}, {"start": 18, "score": 1.0}, {"start": 27, "score": 1.0}, {"start": 36, "score": 1.0}, {"start": 54, "score": 1.0}, {"start": 63, "score": 1.0}, {"start": 72, "score": 1.0}, {"start": 81, "score": 1.0}, {"start": 90, "score": 1.0}, {"start": 153, "score": 1.0}, {"start": 162, "score": 1.0}], "original_rows": [0, 9, 18, 27, 36, 54, 63, 72, 81, 90, 153, 162]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`

### F-60e0fc3873d69cd6: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / index: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-f7245331c3ac1ecb: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / signal: recorrencia de 9 observacoes
- Estado: **suportado**; metodo: `autocorrelacao_detrendida_train_holdout`
- Resultados: `{"period": {"period": 9, "train_corr": 0.9994, "holdout_corr": 0.9994, "score": 0.9994, "n_train": 108, "n_holdout": 72}, "recipe": "identidade", "temporal": {"time_regular": true, "step_days": 1, "period_unit": "dias"}, "note": "Nao implica causa; janela teste nao escolheu periodo"}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-2413bda6e5644542: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / signal: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 4, "anchor": 80, "score": 0.9999, "occurrences": [{"start": 8, "score": 0.99994}, {"start": 17, "score": 0.99999}, {"start": 35, "score": 0.99984}, {"start": 44, "score": 0.99985}, {"start": 62, "score": 0.99998}, {"start": 71, "score": 0.99979}, {"start": 80, "score": 1.0}, {"start": 116, "score": 0.99992}, {"start": 125, "score": 0.99981}, {"start": 134, "score": 0.99989}, {"start": 161, "score": 0.99984}, {"start": 170, "score": 0.99998}], "original_rows": [8, 17, 35, 44, 62, 71, 80, 116, 125, 134, 161, 170]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-74dc1b3ee620cd7e: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / signal: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 6, "anchor": 15, "score": 0.9999, "occurrences": [{"start": 15, "score": 1.0}, {"start": 24, "score": 0.99979}, {"start": 33, "score": 0.99987}, {"start": 42, "score": 0.99989}, {"start": 51, "score": 0.99988}, {"start": 69, "score": 0.99986}, {"start": 78, "score": 0.99996}, {"start": 132, "score": 0.99993}, {"start": 141, "score": 0.99983}, {"start": 150, "score": 0.99981}, {"start": 159, "score": 0.99981}, {"start": 168, "score": 0.99981}], "original_rows": [15, 24, 33, 42, 51, 69, 78, 132, 141, 150, 159, 168]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-fa8ab9fa0d5ae288: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / other: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-c113962f89963bab: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / total: recorrencia de 9 observacoes
- Estado: **suportado**; metodo: `autocorrelacao_detrendida_train_holdout`
- Resultados: `{"period": {"period": 9, "train_corr": 0.9994, "holdout_corr": 0.9994, "score": 0.9994, "n_train": 108, "n_holdout": 72}, "recipe": "identidade", "temporal": {"time_regular": true, "step_days": 1, "period_unit": "dias"}, "note": "Nao implica causa; janela teste nao escolheu periodo"}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-4e6a45d95de5ff97: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / total: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 4, "anchor": 80, "score": 0.9999, "occurrences": [{"start": 8, "score": 0.99994}, {"start": 17, "score": 0.99999}, {"start": 35, "score": 0.99985}, {"start": 44, "score": 0.99986}, {"start": 62, "score": 0.99998}, {"start": 71, "score": 0.9998}, {"start": 80, "score": 1.0}, {"start": 116, "score": 0.99992}, {"start": 125, "score": 0.99981}, {"start": 134, "score": 0.9999}, {"start": 161, "score": 0.99985}, {"start": 170, "score": 0.99999}], "original_rows": [8, 17, 35, 44, 62, 71, 80, 116, 125, 134, 161, 170]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-69cc4754563be65e: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / total: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 6, "anchor": 43, "score": 0.9999, "occurrences": [{"start": 7, "score": 0.99978}, {"start": 16, "score": 0.99991}, {"start": 34, "score": 0.99994}, {"start": 43, "score": 1.0}, {"start": 52, "score": 0.99983}, {"start": 70, "score": 0.99988}, {"start": 79, "score": 0.99991}, {"start": 97, "score": 0.9998}, {"start": 106, "score": 0.99997}, {"start": 151, "score": 0.99998}, {"start": 160, "score": 0.99998}, {"start": 169, "score": 0.9999}], "original_rows": [7, 16, 34, 43, 52, 70, 79, 97, 106, 151, 160, 169]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-2885acffed861287: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / ghost_target: recorrencia de 9 observacoes
- Estado: **suportado**; metodo: `autocorrelacao_detrendida_train_holdout`
- Resultados: `{"period": {"period": 9, "train_corr": 0.9896, "holdout_corr": 0.9886, "score": 0.9886, "n_train": 108, "n_holdout": 72}, "recipe": "identidade", "temporal": {"time_regular": true, "step_days": 1, "period_unit": "dias"}, "note": "Nao implica causa; janela teste nao escolheu periodo"}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-2d222ee2f250b582: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / ghost_target: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 4, "anchor": 76, "score": 0.9994, "occurrences": [{"start": 4, "score": 0.99921}, {"start": 13, "score": 0.99935}, {"start": 31, "score": 0.99807}, {"start": 40, "score": 0.99953}, {"start": 67, "score": 0.99952}, {"start": 76, "score": 1.0}, {"start": 94, "score": 0.99853}, {"start": 103, "score": 0.99954}, {"start": 130, "score": 0.99975}, {"start": 139, "score": 0.99977}, {"start": 157, "score": 0.99936}, {"start": 166, "score": 0.99963}], "original_rows": [4, 13, 31, 40, 67, 76, 94, 103, 130, 139, 157, 166]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-6829f1cae9855abd: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / ghost_target: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 6, "anchor": 11, "score": 0.9978, "occurrences": [{"start": 11, "score": 1.0}, {"start": 38, "score": 0.99805}, {"start": 47, "score": 0.99621}, {"start": 56, "score": 0.99785}, {"start": 65, "score": 0.99661}, {"start": 74, "score": 0.99961}, {"start": 83, "score": 0.99699}, {"start": 101, "score": 0.99806}, {"start": 128, "score": 0.99589}, {"start": 137, "score": 0.9995}, {"start": 146, "score": 0.99672}, {"start": 164, "score": 0.99835}], "original_rows": [11, 38, 47, 56, 65, 74, 83, 101, 128, 137, 146, 164]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-1a11d15e86dbff8e: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / period: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-9842c35d19f8adda: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / base: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-2ac8aa30150e9be5: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / plus: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-8b08b862ea886cc9: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / total: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-4d2be421b86b03cc: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / index: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-7d85580f4e468fce: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.value: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 4, "anchor": 0, "score": 0.9966, "occurrences": [{"start": 0, "score": 1.0}, {"start": 5, "score": 0.99146}, {"start": 11, "score": 1.0}, {"start": 16, "score": 0.99146}, {"start": 22, "score": 1.0}], "original_rows": [0, 5, 11, 16, 22]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-94a0399fe43aea18: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.value: repeticao periodica de um motivo
- Estado: **observado**; metodo: `padrao_das_ocorrencias`
- Resultados: `{"window": 4, "gaps": [5, 6, 5, 6], "source_pattern_rows": [0, 5, 11, 16, 22]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-bdbc6d84cb16f0d8: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.value: subsequencia reaparece
- Estado: **observado**; metodo: `correlacao_de_janelas`
- Resultados: `{"window": 6, "anchor": 0, "score": 1.0, "occurrences": [{"start": 0, "score": 1.0}, {"start": 11, "score": 1.0}, {"start": 22, "score": 1.0}], "original_rows": [0, 11, 22]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-dfcc8d97a1c68afa: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.value: repeticao periodica de um motivo
- Estado: **observado**; metodo: `padrao_das_ocorrencias`
- Resultados: `{"window": 6, "gaps": [11, 11], "source_pattern_rows": [0, 11, 22]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-3b20af5d8e6fb4ca: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.other: tendencia persistente
- Estado: **suportado**; metodo: `spearman_train_holdout`
- Resultados: `{"direction": "crescente", "train_rho": 1.0, "holdout_rho": 1.0}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-8329c1241ac4f81d: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / index ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / counter) + b
- Estado: **hipotese**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 8, "y": 10, "n": 180, "basis": "datas_coincidentes_sem_identidade_confirmada", "slope": 1.0, "intercept": 0.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 117, "holdout_rows": 63}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-c327f32cf53b2868: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / other ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl#records / counter) + b
- Estado: **hipotese**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 8, "y": 12, "n": 180, "basis": "datas_coincidentes_sem_identidade_confirmada", "slope": 0.1, "intercept": 20.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 117, "holdout_rows": 63}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/outros_periodos.jsonl`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-489d7db8927b4652: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / other ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / index) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 10, "y": 12, "n": 180, "basis": "mesma_tabela_mesma_linha", "slope": 0.1, "intercept": 20.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 117, "holdout_rows": 63}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-292dd9a1f739d577: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / total ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / signal) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 11, "y": 13, "n": 180, "basis": "mesma_tabela_mesma_linha", "slope": 1.21639714, "intercept": 16.39462191, "train_corr": 0.89446, "holdout_r2": 0.72459, "train_rows": 117, "holdout_rows": 63}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-1b33f20ba4bba1b9: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / ghost_target ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv#table / signal) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 11, "y": 14, "n": 180, "basis": "mesma_tabela_mesma_linha", "slope": 3.00388613, "intercept": 5.41229172, "train_corr": 0.996, "holdout_r2": 0.99597, "train_rows": 117, "holdout_rows": 63}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-8b603ebe7ea2fba6: Variavel ausente hipotetica entre signal e ghost_target
- Estado: **hipotese**; metodo: `regressao_residual_latente_fora_amostra`
- Resultados: `{"period": 7, "phase": 3, "estimated_effect": 3.9999999, "holdout_gain": 1.0, "holdout_base_rmse": 1.42681, "holdout_augmented_rmse": 0.0, "train_augmented_rmse": 0.0, "n_train": 113, "n_holdout": 67, "latent_is_synthetic": true, "basis": "same_dataset_rows"}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-cdb304a6bb071797: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / base ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / period) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 4, "y": 5, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 2.0, "intercept": -0.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-c0aeaf8ced6e44b1: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / plus ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / period) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 4, "y": 6, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 1.0, "intercept": 5.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-ce0403021f5165eb: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / total ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / period) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 4, "y": 7, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 3.0, "intercept": 5.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-8397c435f4f615cd: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / plus ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / base) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 5, "y": 6, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 0.5, "intercept": 5.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-bfb6d3238975b5a4: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / total ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / base) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 5, "y": 7, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 1.5, "intercept": 5.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-ddfc86e1af803797: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / total ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx#Operacoes / plus) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 6, "y": 7, "n": 46, "basis": "mesma_tabela_mesma_linha", "slope": 3.0, "intercept": -10.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 29, "holdout_rows": 17}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/formulas.xlsx`

### F-6aa00149b61c93eb: /mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / metrics.other ~= a*(/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json#$.items / index) + b
- Estado: **suportado**; metodo: `regressao_cronologica_fora_amostra`
- Resultados: `{"x": 1, "y": 3, "n": 30, "basis": "mesma_tabela_mesma_linha", "slope": 1.0, "intercept": 1.0, "train_corr": 1.0, "holdout_r2": 1.0, "train_rows": 19, "holdout_rows": 11}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/aninhado.json`

### F-199e571945e5ddf6: signal ~= other diferenca_invertida total
- Estado: **suportado**; metodo: `operacao_algebrica_train_holdout`
- Resultados: `{"target": 11, "a": 12, "b": 13, "operation": "diferenca_invertida", "train_rel_mae": 0.0, "holdout_rel_mae": 0.0, "n": 180, "example_rows": ["0", "1", "2"]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

### F-d143dc79af1463fe: other ~= signal diferenca_invertida total
- Estado: **suportado**; metodo: `operacao_algebrica_train_holdout`
- Resultados: `{"target": 12, "a": 11, "b": 13, "operation": "diferenca_invertida", "train_rel_mae": 0.0, "holdout_rel_mae": 0.0, "n": 180, "example_rows": ["0", "1", "2"]}`
- Fontes: `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`, `/mnt/data/MCR_META_V3_FUNCIONAL/examples/dados/serie_temporal.csv`

## Cobertura e pendencias

- Nenhuma pendencia de orcamento informada; ainda pode haver padroes nao identificados.

## Limites de interpretacao

- Sem LLM: algoritmos deterministas e estatisticos, nao inferencia semantica universal.
- Observado/suportado NAO significa causalidade nem regra universal.
- Hipotese de variavel fantasma = explicacao matematica ficticia sujeita a falsificacao.
- O motor nao examina todas as formulas possiveis. Os limites sao configuraveis e auditados.
- Formulas XLSX nao sao executadas; caches podem estar ausentes ou desatualizados.
- Relacoes entre arquivos por data, sem chave de identidade, sao apenas hipoteses.
- Um verificador local confere hashes e formato; nao prova causalidade/verdade cientifica.
