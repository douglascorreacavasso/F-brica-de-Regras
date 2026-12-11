# MCR-META — Arquitetura corrigida V2, resultante da revisão adversarial

## Estado preciso

Este documento consolida correções de PROJETO e validadores protótipo; não afirma que o motor universal de padrões já foi implementado. Os dois papeis (atacante/defensor) são aqui utilizados como método de revisão; o ensaio de 10.000 ciclos foi automatizado em código Python e é reexecutável. Não houve 10.000 debates independentes entre modelos nem treinamento de um motor cognitivo real.

## 1. Propósito inalterado

Um programa único, offline-first, recebe pastas de Excel, JSON, CSV, JSONL, Parquet e resultados de mineradores. Constrói uma representação tipada com origem exata, cruza fórmulas/tempo/relações, procura padrões em padrões, combina ocorrências, busca transformações e variáveis ocultas, recebe sementes humanas sem viciar as conclusões, aprende qual método de investigação empregar e devolve relatório resumido, evidências auditáveis e pacote para IA. Não há limite de janela de tokens; permanecem limites físicos, de busca e de verificabilidade.

## 2. Decisões que mudaram entre V1 e V2

| ID | Problema encontrado | Decisão V2 |
|---|---|---|
| V2-01 | `confirmado` permitido sem provas pelo JSON Schema V1 | Status emitido por verificador de evidência independente; contrato v2 reforçado |
| V2-02 | Campo `evidence` aceita fonte inventada | Resolver caminhos autorizados, conferir hash real, usar manifesto de fontes imutável por execução |
| V2-03 | Testes podem ser apenas IDs fictícios | Registro de execuções verificável, com fonte, batch, split, avaliação e resultado |
| V2-04 | Uma observação duplica em pastas distintas | Proveniência e deduplicação por conteúdo + evento de origem |
| V2-05 | Chaves iguais produzem cruzamentos falsos | Join tipado por namespace/escopo, cardinalidade e confiança, sem fusão irreversível |
| V2-06 | Falta de unidade comparável | Unidades, moeda e escala explícitas; conversão rastreada |
| V2-07 | Datas e fusos silenciosamente misturados | Timestamps UTC + timezone original + precisão e calendário preservados |
| V2-08 | Datas DD/MM ambíguas | Suspender comparação até resolver locale, ou registrar múltiplas hipóteses |
| V2-09 | Fórmula Excel sem cache parece zero | `UNKNOWN`, fórmula original e dependências; nada de forçar cálculo não suportado |
| V2-10 | Strings de fórmulas escondem equivalência | AST simbólica com domínio, normalização e prova/contraexemplo quando cabível |
| V2-11 | Coincidência em poucas amostras vira identidade | Não equivaler por coincidência de amostras; usar teste simbólico/contraexemplo |
| V2-12 | Padrão aparece em janelas sobrepostas | Contar independência efetiva de ocorrências e eventos |
| V2-13 | Busca ignora transformações de escala | Assinaturas e índices multiescala e transformação registrada |
| V2-14 | Análise temporal olha o futuro | `prediction_cutoff`, splits de evento e janela purgada; nenhuma feature futura |
| V2-15 | Amostragem irregular forçada em FFT regular | Validação da regularidade; algoritmo alternativo ou reamostragem declarada |
| V2-16 | Pista humana vira verdade | Prioridade independente de prova; orçamento de descoberta livre garantido |
| V2-17 | Fantasma pode memorizar cada linha | Penalidade de complexidade, identifiabilidade e validação em período não visto |
| V2-18 | `simulado` e `observado` misturados | Tabelas/labels separadas + proibição de uso de sintético como prova única |
| V2-19 | Milhões de testes elevam falso positivo | Controles de multiplicidade e nulos adequados à série, com testes de falsificação |
| V2-20 | Agregação esconde subgrupos | Comparações estratificadas, confounders, Simpson e seleção de população |
| V2-21 | Seleção de estratégia vê conjunto final | Meta-aprendizado com validação aninhada e teste imutável reservado |
| V2-22 | Loops recursivos se multiplicam | IDs canônicos, deduplicação, detecção de ciclos, limites e fila de hipóteses pendentes |
| V2-23 | Corromper checkpoint permite retomada errada | Checksum de estado, commit atômico, versionamento e replay idempotente |
| V2-24 | Assumir GPU ilimitada | Scheduler de VRAM com lotes, fallback CPU, monitoramento e backpressure |
| V2-25 | Dados podem injetar ordens no motor | Entradas tratadas como dados; nada de executar macros, texto de célula ou DSL arbitrária |

## 3. Uma aplicação, não 25 serviços

Camadas internas (módulos de código; NÃO agentes/processos autônomos adicionais):

1. **Ingestão e snapshot:** fontes são imutáveis para uma execução, hashes; importação tipada; leitura segura Excel fórmula vs cache; preserva expressão matemática, localização e vínculos.
2. **Modelo universal:** tabelas e séries em armazenamento colunar; grafo de dependências, identidade de observação e genealogia de padrões; índice temporal que guarda timezone, tempo e intervalo de validade.
3. **Explorador dual:** concorrência entre fila livre e fila guiada por padrões-semente; projeções por escala, tempo, atributos, expressões simbólicas, diferenças, relações de grafos e combinações de resultados.
4. **Investigador de fantasmas:** gera fatores latentes sob restrições, penaliza graus de liberdade, procura previsão discriminante e mantém a condição `NAO_IDENTIFICAVEL`.
5. **Meta-aprendizado:** histórico de estratégia → problema → resultados/erros/custo → teste inédito; compõe receitas em DSL delimitada, com rollback e aprovação por critérios mensuráveis.
6. **Verificador de provas:** serviço interno independente do investigador; faz validação de fonte, splits, independência e qualidade inferencial; decide a classe de evidência admissível.
7. **Escalonador CPU/GPU/RAM/disco:** usa CPU para junções e parsing, CUDA opcional onde medir ganho, RAM para cache, disco para lotes grandes e checkpoints atômicos.
8. **Exportador:** resumo humano curto, JSON compacto para IA com IDs, relatório técnico, registro completo de métodos, negativos e evidências.

## 4. Fluxo corrigido

```text
pastas e arquivos                       biblioteca de sementes / receitas
       |                                             |
       v                                             v
snapshot/hash/fonte -----------------> importacao tipada e proveniencia
       |                                             |
       +------------------------+--------------------+
                                |
                       grafo tipado e series
                                |
                  +-------------+-------------+
                  |                           |
          busca livre                  busca guiada
                  |                           |
                  +------------+--------------+
                               |
              descobertas/transformacoes/relacoes
                               |
                  padroes hierarquicos recursivos
                               |
                      fantasmas candidatos
                               |
              TESTES DE FALSIFICACAO/PROVAS
                               |
         +---------------------+-------------------+
         |                     |                   |
       validar              rejeitar             pendente
         |                     |                   |
         +---------------------+-------------------+
                               |
                  metricas de acerto/custo
                               |
           aprender politicas de busca (sandbox)
                               |
               continuar/retomar investigacao
                               |
              relatorio + JSON IA + evidencias
```

## 5. Contrato de evidência: proibida autopromoção

- O descobridor pode propor uma `hypothesis`, nunca autodeclarar `confirmed` sem prova validada.
- O verificador confere o SHA real do conteúdo de origem com o hash em manifesto congelado (e impede path traversal).
- O verificador consulta IDs de testes realmente executados, checa resultado `passed`, conjuntos de avaliação e dependência entre lotes.
- Deve haver validação fora da amostra; se não existe amostra independente suficiente, resultado é `inconclusivo/suportado`, nunca confirmado por conveniência.
- `confirmed` nunca significará causalidade automática; somente satisfazer a definição específica e pública daquele tipo de teste.
- Uma lista de IDs de teste escrita por qualquer minerador **não é uma prova**: o registro auditado precisa existir e ser verificável.
- JSON Schema sozinho valida o FORMATO, não a autenticidade. `gate_de_evidencias.py` mostra a necessidade de verificação dinâmica.

## 6. Pesquisa de padrão temporal recorrente que o usuário identificou

Para padrão visto em um único período e não localizado por análise superficial:

1. Importar descrição/semente e fontes originais, separar confiança da semente de confiança da conclusão.
2. Procurar igualdade exata dentro do mesmo tipo de dados e em arquivos diferentes.
3. Normalizar e comparar invariantes de forma, variação de amplitude, escala, sinal e tempo (somente se semanticamente válidos).
4. Buscar a mesma sequência sob dilatação temporal, deslocamento, ruído, interrupções e reagrupamento de eventos.
5. Examinar períodos automaticamente em várias resoluções e mudanças de regime.
6. Procurar versões parciais do padrão, combinadas com outras sequências, sem contar janelas sobrepostas como provas independentes.
7. Explicar diferenças por dados observados antes de criar variáveis fantasmas. Uma hipótese fantasma precisa produzir previsão nova discriminante.
8. Exigir evidência fora da amostra. Sem ocorrência, registrar `nao_localizado_nas_buscas_feitas`, incluindo operações, intervalos, tolerâncias, arquivos processados e orçamento consumido.
9. Reabrir buscas antigas quando nova transformação aprendida for útil, sem reutilizar como teste final os dados empregados para selecionar a transformação.

## 7. Meta-aprendizado que generaliza

A função não é simplesmente aumentar a pontuação com 10.000 buscas. Para cada receita:

- Dados de desenvolvimento (A): aprende operadores e candidatos.
- Validação de estratégia (B): escolhe parâmetros/heurísticas.
- Avaliação final intocada (C): mede generalização real.
- Rotina de replay e rollback: se nova receita piora qualquer critério crítico, bloqueia promoção ou ativa revisão humana.
- Métricas: taxa de descoberta recuperada, precisão, falsos achados por orçamento de busca, independência de replicações, custo CPU/GPU, memória, energia, estabilidade de resultados e geração de prova.
- Novas regras ficam em DSL sandbox. O programa pode gerar receitas, **não** executar diretamente código arbitrário minerado de arquivos sem validação adicional.
- Generalização entre domínios é medida: séries temporais, tabelas Excel, logs, grafos de fórmulas, e dados inéditos não vistos na mineração.

## 8. Recursos de hardware: uso intensivo com limites reais

- **CPU:** leitura, parsing, joins tipados, AST simbólica, grafos esparsos, testes de integridade.
- **CUDA/GPU:** lotes dense de distâncias, kernels matriciais, embeddings opcionais e modelos numéricos. Usar somente quando disponível e comprovadamente mais eficiente.
- **RAM:** cache e índices; reserva de memória para o sistema e buffers de disco.
- **SSD/HD:** dados brutos versionados ou referências de leitura, Parquet, streaming, grafos em disco, histórico/recursos e checkpoints.
- **Scheduler:** orçamento parametrizado e reserva térmica; fraciona batches ao medir pressão de VRAM, mas isso é diferente de testar kernel CUDA real.
- A escala dos dados pode exceder a RAM usando streaming, mas tempo de processamento e limites físicos continuam existindo. O espaço de todas as possíveis fórmulas é matematicamente infinito: a busca emprega prioridades e critérios de parada.

## 9. Formato dos resultados

```
RUN_YYYYMMDD_id/
  manifesto_fontes.json         # fonte, hash, tipo, validade e permissões
  dados_normalizados/           # colunas e tipos, cache e fórmulas separados
  grafo_dependencias.parquet    # relações tipadas, prova e versão
  padroes.jsonl                 # resultados / instâncias / períodos / transformações
  hipoteses_fantasmas.jsonl     # variáveis latentes, hipótese, evidência e refutação
  estrategias.jsonl            # histórico dos métodos, custos, datasets e resultados
  testes_validados.jsonl        # prova de teste independente, sem vazamento
  resumo_para_ia.json          # top K, contexto mínimo, fontes, graus de confiança
  relatorio_humano.md           # breve, verificável, com inconclusões explícitas
  fila_pendente.jsonl           # buscas faltantes / motivação / orçamento
  checkpoint/                  # hashes e retomada idempotente
```

Estrutura de resultado recomendada:

```json
{
  "finding_id": "F-123",
  "status": "hipotese",
  "title": "Sequencia reaparece sob escala temporal",
  "periods": ["P1", "P7", "P23"],
  "method": "normalizacao + alinhamento temporal",
  "evidence_ids": ["E-13", "E-14"],
  "counterexamples": ["E-20"],
  "holdout": {"evaluated": false, "reason": "pendente"},
  "next_test": "procurar ocorrencia independente fora da amostra",
  "details_ref": "findings/F-123.json"
}
```

## 10. Cinco etapas de implementação verificável

**M1 — Ingestão:** ler corretamente 20 abas e fórmulas, importar JSONs aninhados, identificar datas, hashes e o grafo de dependências; testar contra fonte original com amostras anotadas.

**M2 — Investigação:** padrões temporais e algébricos multiescala; variantes escondidas; janelas sobrepostas; dataset nulo e múltiplos testes.

**M3 — Fantasmas:** variável oculta real plantada vs fantasia com parâmetro por linha; medir generalização e identifiabilidade.

**M4 — Meta-aprendizado:** selecionar estratégia que generaliza em diferentes tipos de dados, mantendo testes finais inéditos. Receitas executáveis em DSL delimitada.

**M5 — Escala e integração:** processamento maior que RAM, checkpoints, interrupção, CUDA real em hardware com CUDA, relatórios IA, API com mineradores e Fábrica.

Critério universal de promoção: evidência por teste em implementação real, cobertura sobre benchmark, fonte íntegra, ausência de regressão crítica. A aprovação do protótipo de validadores **não** substitui esta implantação.

## 11. Lacunas ainda abertas e ataques que precisam de engenharia posterior

1. Interpretação de Excel complexo (`INDIRECT`, `OFFSET`, links externos, fórmula dinâmica, funções voláteis, referência 3D, nomes definidos): montar gramática e semântica suportada sem prometer leitura perfeita.
2. Diferença entre correlação, causalidade e causalidade sob confusão não identificável.
3. Calibração real de falsos positivos sob múltiplas buscas adaptativas dependentes.
4. Identificabilidade de variáveis latentes com fontes escassas.
5. Dados temporais não estacionários e conceitos que mudam entre períodos.
6. Reconciliação de datasets com conflitos não resolvíveis de IDs ou unidades.
7. Escala real em arquivo enorme; DuckDB/Parquet e núcleos CUDA ainda não estão implementados.
8. Aprendizado de novas estratégias que aumentem recall sem causar explosão computacional.
9. Interpretação de resultados de mineradores de modelos: inferir comportamento não equivale a extrair todas as regras de pesos neurais.
10. Sistema de provas de execução resistente a registros fabricados por processo com privilégios: exige mecanismo de confiança e logs verificáveis mais fortes.

**Recomendação:** começar por M1-M2 e por validadores de evidência reais, não pela interface futurista nem por prometer detecção de qualquer padrão no universo de dados.
