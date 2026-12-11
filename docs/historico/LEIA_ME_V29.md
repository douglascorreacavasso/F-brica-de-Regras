# Fábrica de Regras — MRE 29.0, entrega incremental
Data: 11/12/2026. Projeto independente, local, especializado em regras, com exportação de candidatos para integração futura ao NERAEL. Não é a Fábrica de Metacognição; o motor metacognitivo integrado auxilia a seleção de estratégias.

## Executar
Windows: extraia o ZIP, instale Python 3.10+ com Tkinter, execute INSTALAR_DEPENDENCIAS.bat (precisa de rede ou pacotes locais), depois ABRIR_FABRICA.bat. Linux: instale as dependências de PROGRAMA/requirements-multimodal.txt e Tkinter do sistema; execute `sh abrir_fabrica.sh`. Sem internet durante a análise. Para CLI: `python PROGRAMA/fabrica.py arquivo.json outro.txt --rotulo rotulo --exportar pacote.json`. A base fica em `~/.fabrica_regras/regras.sqlite`. Os arquivos selecionados não são modificados.

## Formatos e limites
CSV/JSON/JSONL com objetos e campo-alvo booleano: regras proposicionais por exemplos, candidatos estruturais. Texto UTF-8: extração de condicionais SE/ENTÃO, não interpretação semântica. Grafo JSON: `{"nodes":[{"id":"a"},{"id":"b"}],"edges":[{"source":"a","target":"b","type":"relacao"}]}`. Imagens: dimensões, canais e cor média. WAV/áudio suportado por soundfile: duração, taxa, canais e amostra acústica de até 10 s; vídeo OpenCV: dimensões, taxa, quadros e mudança visual média em até 12 quadros. Lote de modalidades na mesma interface; cada fonte é analisada individualmente. Não há fusão semântica multimodal, interpretação de linguagem natural, OCR ou transcrição automática. Não há regras de causalidade comprovadas. Limite de 64 MiB por arquivo, 10 mil registros para indução e 25 MP por imagem. Não execute arquivos externos: os materiais de referência são preservados, não instalados automaticamente.

## Alterações
- Lógica de quatro valores por pares de evidência (Belnap), simétrica na ordem das condições, None tratado como desconhecido, validação de tipos e regras, suporte a termo vazio.
- Hash de autorização inclui ID, conteúdo, conclusão, camada e estado. Hashes antigos devem ser recalculados após revisão da autoridade; hash não é assinatura criptográfica de identidade, manifesto deve ser confiável. Não há autorização automática dos candidatos.
- Identificadores de hipóteses incluem conclusão. Separação por grupos de atributos, classes avaliadas individualmente e validação conservadora para poucas amostras distintas. Busca com limite explícito de 100 mil combinações e 2 mil termos selecionados; isso pode reduzir a capacidade de descobrir regras complexas. A indução antiga do ano bissexto continua acertando todos os exemplos, mas a classificação passa a candidato pela falta de diversidade. Teste correspondente ajustado; versões anteriores preservadas.
- Prova externa adicional para estratégias MRE em meta.py; outros motores mantêm seu funcionamento original. Não houve reengenharia completa do MFO/MRC ou validação de todas as estratégias legadas.
- Recuperação da dependência MCR original do próprio pacote (original_mcr/). Banco SQLite transacional com deduplicação, versões, hash e exportação JSON atômica. Interface Tk violeta/dourado, importação por lote, relatório, exportação; sem editor completo, controle de GPU, fila persistente, fusão multimodal ou instalador Windows nativo.
- Nenhum material-base ou código histórico foi descartado. Os arquivos de referência não foram individualmente auditados.

## Testes reproduzíveis
Em PROGRAMA:
`python bancada.py --ciclos 10000` — 7 verificadores por ciclo, sementes distintas, 70.000 verificações. Checkpoint a cada 100 ciclos e ao encontrar falha; `--retomar` só aceita mesmo código e checkpoint sem falha. Não são agentes LLM independentes. Não há 10 mil reescritas automáticas do código. Correções foram feitas em rodadas manuais e revalidadas. Resultados em RESULTADOS/bancada_v29.json.
`python estresse_governanca.py 10000` — 10.000 casos históricos reexecutados; resultado original preservado em RESULTADOS/HISTORICO_ORIGINAL.
`python -m unittest test_motores_v28_1 test_fabrica_v29 -v` — 39 testes. O caminho de dependência original já é incluído pelo teste legado. Em Linux com Xvfb: `xvfb-run -a python test_interface_virtual.py` — abertura, importação e exportação com diálogos simulados. Windows e GPU reais não homologados.

## Integração
Exportação `nerael.rules.candidates/1`: inclui regras, versões, hashes, análises e avisos. A importação no NERAEL ainda precisa de adaptador compatível; não se afirma que o NERAEL já consome o pacote. A biblioteca de regras é distinta dos dados brutos. Não se afirma ausência de bugs. A validação de generalização e ruído em todos os cenários históricos, novas famílias relacionais/temporais e integração completa dos adaptadores históricos continuam pendentes.

## Organização do ZIP
O arquivo ORIGINAL_INTEGRAL/fabricas de regras.rar preserva integralmente o pacote recebido, incluindo MATERIAL_BASE, COPIA_13NOV2026, resultados históricos e código original. Extraia esse RAR separadamente quando precisar dos materiais de referência. PROGRAMA e original_mcr já estão extraídos e prontos para instalação de dependências.
