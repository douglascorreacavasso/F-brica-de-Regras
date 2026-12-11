# MCR-META — revisão Atacante × Defensor em 10 etapas

**Escopo:** revisão de projeto V1 e testes contra protótipos de regras de aceitação. **Não** é execução do motor completo, nem 10.000 conversas de LLMs independentes. A bateria automática de 10.000 ciclos usa casos parametrizados de 25 famílias de risco; esta revisão agrupa os achados por mecanismo.

## 1 — Importação e preservação da verdade

**Atacante:** Excel pode ter fórmula mas nenhum cache; bibliotecas podem entregar `None`. Quem interpreta `None=0` cria informação falsa. Duplicatas e dados importados sob duas pastas diferentes tornam 1 observação em 2 evidências.

**Defensor:** congelar snapshots somente leitura, hash por conteúdo e referência exata de célula; separar texto da fórmula, valor cacheado, erro, cálculo próprio e fonte. Deduplicar por hash e proveniência, não só pelo nome do arquivo. Marcar valor de fórmula não avaliada como `UNKNOWN`.

**Teste realizado:** `excel_cache_vazio`, `duplicata_multifonte`, `nulo_nao_e_zero`.

**Ajuste V2:** importação com validade explícita de cache, identidade de observação e campos de origem obrigatórios.

## 2 — Cruzamentos fabricados por identificadores

**Atacante:** IDs iguais em arquivos de empresas, ambientes e intervalos distintos podem não designar o mesmo objeto. JOIN muitos-para-muitos pode multiplicar ocorrências e produzir correlações artificiais. Unidades `m` e `cm` ou horas em fusos diferentes aparentam igualdade.

**Defensor:** chaves compostas com escopo; cardinalidade comprovada; unidade e timezone como metadados obrigatórios para junções entre domínios; join candidato é hipótese, não fato.

**Teste:** `colisao_identificador`, `join_muitos_para_muitos`, `unidades_incompativeis`, `fuso_horario`.

**Ajuste V2:** registro de plano de junção `join_proposal` com evidência, cardinalidade e motivo de rejeição.

## 3 — Padrões temporais que nunca existiram

**Atacante:** um FFT aplicado a registros irregulares sugere ciclos; um padrão sazonal agregado pode esconder mudanças de regime; dados futuros podem entrar indevidamente nas variáveis usadas para prever o passado.

**Defensor:** validar relógio, intervalos e amostragem; impedir `feature_timestamp > prediction_cutoff`; escolher métodos próprios para irregularidade; exigir validação temporal fora da amostra, com intervalo de purga quando dados derivados compartilham janelas.

**Teste:** `periodo_amostragem_irregular`, `data_ambigua`, `vazamento_futuro`, `vazamento_treino_teste`.

**Ajuste V2:** regras de tempo formalizadas no contrato de série, com comparações sempre em UTC e calendário local preservado.

## 4 — Falsear repetição com janelas e duplicatas

**Atacante:** 20 janelas altamente sobrepostas podem contar como 20 ocorrências independentes de um mesmo motivo. Um padrão normalizado pode ser descartado se só se procura igualdade de valores brutos.

**Defensor:** usar não sobreposição ou tamanho efetivo de amostra; guardar transformações que tornam dois motivos equivalentes; exigir teste que discrimine coincidência e regra.

**Teste:** `janelas_sobrepostas`, `motivo_amplitude_transformada`.

**Ajuste V2:** identidades de padrão dependem de transformação e domínio de equivalência, não apenas de um vetor de números.

## 5 — Padrões fantasmas perfeitos e falsos

**Atacante:** inserir um parâmetro desconhecido por observação faz qualquer conjunto de dados se encaixar perfeitamente. Um fator latente pode prever o treino e falhar completamente nos períodos seguintes.

**Defensor:** custo de complexidade (MDL/AIC/BIC quando aplicáveis), busca por explicações mais simples, teste fora da amostra e a categoria `NAO_IDENTIFICAVEL`. Variáveis sintéticas nunca promovidas por seu próprio ajuste.

**Teste:** `fantasma_complexidade`, `fantasma_sem_generalizacao`.

**Ajuste V2:** separação física dos conjuntos `observed`, `derived` e `hypothetical`, inclusive na persistência.

## 6 — Usuário apontou uma pista: não virar obrigação

**Atacante:** prioridade de semente 0,99 pode induzir o motor a registrar `confirmado` mesmo sem uma ocorrência independente. Por outro lado, reduzir tudo a igualdade estrita perde manifestações por escala/tempo.

**Defensor:** uma pista governa orçamento de busca, mas não o status da descoberta; parte fixa do orçamento sempre para exploração livre; comparar achados com transformações válidas e registrar tentativas malsucedidas.

**Teste:** `semente_nao_e_prova`, `motivo_amplitude_transformada`.

**Ajuste V2:** distinção imutável entre `seed_priority` e `evidence_strength`.

## 7 — Erros em fórmulas

**Atacante:** `(x+y)` e `(y+x)` são equivalentes matematicamente, mas diferentes como strings; duas fórmulas podem coincidir em poucas amostras e divergir em geral.

**Defensor:** AST e simplificação simbólica restrita, assumindo explicitamente domínios, tolerâncias e precondições. Testes empíricos ajudam mas não substituem prova algébrica quando disponível.

**Teste:** `excel_expressao_equivalente`, `excel_falsa_equivalencia`.

**Ajuste V2:** motor simbólico limitado, resultado `equivalente`, `nao_equivalente`, `inconclusivo` com contraexemplo ou derivação.

## 8 — Ataque ao registro de evidências

**Atacante:** contrato `finding.schema.json` V1 aceita `status="confirmado"` com lista `evidence=[]` e `methods=[]` vazias. Mesmo um JSON Schema V2 que exija campos pode receber valores inventados (hash de uma fonte inexistente e nomes de testes imaginários).

**Defensor:** status depende de verificador de provas de runtime, que consulta dados de fato, valida hash real, autenticidade de testes e independência de conjuntos. O JSON Schema V2 exige metadados estruturados, mas não substitui a verificação material.

**Teste:** validação V1/V2 via `jsonschema`; seis provas reais adicionais (fonte modificada, teste inventado, lote repetido, leakage, manifesto falso, path traversal).

**Ajuste V2:** campo `status` é resultado da camada de verificação e não deve ser gravável como verdade por geradores ou mineradores.

## 9 — Autoaprendizado sem autoengano

**Atacante:** entre milhões de estratégias, algumas terão escores excelentes por acaso. A escolha adaptativa olhando repetidamente o conjunto de teste contamina o próprio teste. Agregar grupos pode inverter o sinal das relações individuais (paradoxo de Simpson).

**Defensor:** separar treino, validação de estratégia e teste final realmente intocado; controles de descoberta múltipla apropriados ao tipo de dependência; avaliações estratificadas; custo computacional integrado à promoção. Retirar privilégio de qualquer estratégia que tenha violado isolamento temporal.

**Teste:** `multiplas_hipoteses`, `paradoxo_agregacao`; **a auditoria não valida a solução completa de meta-aprendizado**, pois o sistema ainda não existe.

**Ajuste V2:** governança de experimentos aninhados e congelamento de benchmark, além de penalidade contra estratégias que não generalizem.

## 10 — Robustez operacional

**Atacante:** loop de dependência entre regras bloqueia processos; checkpoint alterado pode ser usado para retomar estado incoerente; lote maior que VRAM derruba kernel; células podem carregar frases tentando alterar decisões.

**Defensor:** detector de ciclos, integridade de checkpoint por hash, scheduler de lotes com fallback CPU, tratamento de conteúdo do arquivo estritamente como dado, sandbox de receitas.

**Teste:** `ciclo_grafo`, `checkpoint_corrompido`, `orcamento_gpu`, `injecao_em_celula`.

**Ajuste V2:** isolamento de recursos, checkpoints verificáveis e cadeia de versões de estratégias.

---

## Conclusão da revisão

Os riscos mais graves são **(a) falsa promoção de hipótese a fato, (b) vazamento temporal, (c) fusão indevida de registros e (d) overfitting recursivo**. Em segundo plano, mas igualmente impeditivos para produção, estão ingestão fiel, integridade, custo e ausência de benchmark real. A V2 só pode ser considerada pronta após construir o motor, repetir testes contra implementações reais e executar datasets inéditos representativos do usuário.
