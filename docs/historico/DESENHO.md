# 4 – fabricas de regras

*Pasta criada pelo Claude em 13/11/2026. Texto do Douglas copiado do documento "LISTA DESENVOLVER DOMINGO" (v5) sem mudar palavras; o resto é organização e sugestão.*

**Estado:** já existe (desenho atual abaixo)

## Regras
- Vale o processo geral: ver `00 - LEIA-ME.md` na pasta de cima.

## Desenho atual (o que existe hoje)

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FABRICA_REGRAS_V1\MOTORES_MCR_V28\motores_v28_1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 25 arquivos, 2.0 MB
- Tipos: .py 10, .json 9, .txt 6

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `RESULTADOS/` | pasta (15 arq.) |  |
| `estresse_10mil.py` | arquivo | 10 mil casos inéditos por programa, com oráculo (Claude, 11/11/2026). |
| `estresse_governanca.py` | arquivo | 10 mil ataques de governança (famílias da auditoria V28.1 da outra IA) contra os motores V28.2 do Claude. |
| `estresse_meta.py` | arquivo | 10 mil tarefas em sequência para o motor de metacognição (Claude, 11/11/2026). |
| `mcr_melhorias.py` | arquivo | MCR-META 3.1 — melhorias sobre o MCR-META V3 de outra IA (Claude, 11/11/2026). O original fica intocado em original_mcr. |
| `meta.py` | arquivo | MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender. |
| `mfo.py` | arquivo | MFO-28.1 — Motor de Fórmulas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mrc.py` | arquivo | MRC-28.1 — Motor de Receitas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mre.py` | arquivo | MRE-28.1 — Motor de Regras (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `test_motores_v28_1.py` | arquivo | Os 16 testes do protótipo V28 portados para a V28.1 (mesmo comportamento) + testes das partes novas. |
| `teste_cuda.py` | arquivo | Versão CUDA: 10 mil comparações GPU (float32) x CPU (float64) da correlação por janela do MCR, e medida de velocidade. |

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FABRICA_REGRAS_V1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 459 arquivos, 360.3 MB
- Tipos: .json 148, .py 106, .png 59, .jsonl 48, .md 35, .txt 34, .csv 7, .err 6, .bat 5, .html 3

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `DESTILACAO_COMPORTAMENTO_V1/` | pasta (35 arq.) |  |
| `DESTILACAO_PAGINADA_V1/` | pasta (73 arq.) |  |
| `EXTRAIR_AUDIO/` | pasta (10 arq.) |  |
| `EXTRAIR_IMAGEM/` | pasta (4 arq.) |  |
| `FILTROS_EDICAO/` | pasta (24 arq.) |  |
| `FILTROS_PHOTOLAB/` | pasta (48 arq.) |  |
| `MOTORES_MCR_V28/` | pasta (151 arq.) |  |
| `REGRAS_DE_FORA/` | pasta (15 arq.) |  |
| `adaptador_audio.py` | arquivo | ADAPTADOR DE ÁUDIO da fábrica de regras (Claude, 10/11; Douglas: fábrica para áudios). Igual à de imagem: um par ANTES/DEPOIS de |
| `adaptador_conversa.py` | arquivo | ADAPTADOR DE CONVERSA da fábrica de regras (Claude, 10/11; Douglas: "uma fábrica para conversar comigo"). |
| `adaptador_documento.py` | arquivo | ADAPTADOR DE DOCUMENTOS da fábrica de regras (Claude, 10/11; Douglas: fábrica para documentos; a bateria 13 dele ataca "títulos sem |
| `adaptador_enem.py` | arquivo | ADAPTADOR ENEM da fábrica de regras (Claude, 10/11). Material: o pacote do Douglas ARCH_NEURAL_ENEM_EXATAS_PORTUGUES_GRAFICOS |
| `adaptador_estilo.py` | arquivo | ADAPTADOR DE ESTILO da fábrica de regras (Claude, 10/11; Douglas 02:36: "fotos que peguei de um programa que gera filtros ... ele deve |
| `adaptador_imagem.py` | arquivo | ADAPTADOR DE IMAGEM da fábrica de regras (Claude, 10/11; Douglas 09/11: "se eu tiver uma imagem de antes e depois, melhor ainda: |
| `adaptador_imagem_v1_backup.py` | arquivo | ADAPTADOR DE IMAGEM da fábrica de regras (Claude, 10/11; Douglas 09/11: "se eu tiver uma imagem de antes e depois, melhor ainda: |
| `adaptador_multimodal.py` | arquivo | ADAPTADOR DE DADOS MULTIMODAIS da fábrica de regras (Claude, 10/11): o valor está NA IMAGEM (gráfico de barras, de linhas, eixo |
| `com_trava.py` | arquivo | Roda um comando pesado só com a trava de processo pesado livre (combinado entre conversas, 10/11). |
| `destilar_modelos.py` | arquivo | DESTILAR MODELOS DE FORA EM REGRAS DO NERAEL (Claude, 10/11; pedido do doug pela conversa principal). |
| `ESTADO_ESTEIRA_RODADA3.json` | arquivo |  |
| `esteira_extracao_rodada3.py` | arquivo | ESTEIRA SOZINHA da rodada 3 (Claude, 10/11; doug 13:46Z: "rode sem precisar do Claude ... vá até o final"). |
| `estresse_audio.py` | arquivo | ESTRESSE DA FÁBRICA DE ÁUDIO (Claude, 10/11). Um EFEITO ESCONDIDO (1 ou 2 pulsos, parâmetros contínuos) faz pares antes/depois |
| `estresse_audio_milhao_v1.json` | arquivo |  |
| `estresse_audio_piloto.json` | arquivo |  |
| `estresse_audio_piloto10.json` | arquivo |  |
| `estresse_audio_piloto11.json` | arquivo |  |
| `estresse_audio_piloto12.json` | arquivo |  |
| `estresse_audio_piloto2.json` | arquivo |  |
| `estresse_audio_piloto3.json` | arquivo |  |
| `estresse_audio_piloto4.json` | arquivo |  |
| `estresse_audio_piloto5.json` | arquivo |  |
| `estresse_audio_piloto6.json` | arquivo |  |
| `estresse_audio_piloto7.json` | arquivo |  |
| `estresse_audio_piloto8.json` | arquivo |  |
| `estresse_audio_piloto9.json` | arquivo |  |
| `estresse_conversa.py` | arquivo | ESTRESSE DA FÁBRICA DE CONVERSA (Claude, 10/11). Cada rodada é uma conversa curta sorteada: o Douglas diz fatos (com jeitos |
| `estresse_conversa_milhao_v1.json` | arquivo |  |
| `estresse_conversa_milhao_v2.json` | arquivo |  |
| `estresse_conversa_teste.json` | arquivo |  |
| `estresse_conversa_teste2.json` | arquivo |  |
| `estresse_conversa_teste3.json` | arquivo |  |
| `estresse_documento.py` | arquivo | ESTRESSE DA FÁBRICA DE DOCUMENTOS (Claude, 10/11). Pedidos sorteados (formato, seções nomeadas, abas, colunas, mínimo de palavras, |
| `estresse_documento_aceite_milhao_v1.json` | arquivo |  |
| `estresse_documento_aceite_regr_lista.json` | arquivo |  |
| `estresse_documento_aceite_teste.json` | arquivo |  |
| `estresse_documento_milhao_v1.json` | arquivo |  |
| `estresse_documento_regr_lista.json` | arquivo |  |
| `estresse_documento_teste.json` | arquivo |  |
| `estresse_documento_teste2.json` | arquivo |  |
| `estresse_enem.py` | arquivo | ESTRESSE DA FÁBRICA — ENEM (Claude, 10/11; Douglas: "estressa ao máximo com 1 milhão de testes antes de implementar"). |
| `estresse_enem_milhao_v1.json` | arquivo |  |
| `estresse_enem_milhao_v2.json` | arquivo |  |
| `estresse_enem_teste.json` | arquivo |  |
| `estresse_enem_teste2.json` | arquivo |  |
| `estresse_enem_teste3.json` | arquivo |  |
| `estresse_enem_teste4.json` | arquivo |  |
| `estresse_enem_teste5.json` | arquivo |  |
| `estresse_enem_teste6.json` | arquivo |  |
| `estresse_enem_teste7.json` | arquivo |  |
| `estresse_estilo.py` | arquivo | ESTRESSE DO APRENDIZADO DE ESTILO (Claude, 10/11). Um ESTILO ESCONDIDO (cor/tom sorteados + às vezes uma textura) é aplicado numa |
| `estresse_geral.py` | arquivo | ESTRESSE DA FÁBRICA GENERALIZADA (Claude, 10/11). Um fluxo MISTURADO de materiais (sons, questões, gráficos, conversas, pedidos de |
| `estresse_geral_piloto1.json` | arquivo |  |
| `estresse_geral_piloto2.json` | arquivo |  |
| `estresse_imagem.py` | arquivo | ESTRESSE DA FÁBRICA DE IMAGEM (Claude, 10/11). Um FILTRO ESCONDIDO (receita sorteada com parâmetros contínuos, fora da grade da |
| `estresse_imagem_milhao_v2.json` | arquivo |  |
| `estresse_imagem_paralelo_teste.json` | arquivo |  |
| `estresse_imagem_paralelo_teste2.json` | arquivo |  |
| `estresse_imagem_piloto.json` | arquivo |  |
| `estresse_imagem_piloto2.json` | arquivo |  |
| `estresse_imagem_piloto3.json` | arquivo |  |
| `estresse_imagem_piloto4.json` | arquivo |  |
| … | | (lista cortada) |

## Fábrica: MRE-28.1 — Motor de Regras
Arquivo principal: `mre.py` (cópia em `COPIA_13NOV2026\motores_v28_1`).

![fluxo atual](fluxo_atual.png)

### Como funciona hoje
1. Observações (fatos verdadeiro/falso/desconhecido/conflitante)
2. Exemplos rotulados (às vezes com erro)
3. Separa treino e holdout
4. Busca exaustiva de regras curtas E/OU/NÃO + exceções (bits)
5. Escolhe a menor regra que explica o treino (Occam)
6. Valida no holdout: candidato ou validado_holdout
7. Autorização presa ao conteúdo (hash) e precedência por camada
8. Decide ação; candidato não decide

### Pesquisa de melhorias (13/11/2026)
- **[Popper (ILP)](https://github.com/logic-and-learning-lab/Popper)** — aprende regras lógicas com variáveis (relações entre objetos), não só E/OU de atributos: a regra deixa de ser só "proposicional".
- **[MagicPopper](https://github.com/celinehocquette/magicpopper)** — Popper que aprende também constantes ("valores mágicos") dentro da regra.
- **[wittgenstein (RIPPER/IREP)](https://pypi.org/project/wittgenstein/)** — aprende conjuntos de regras legíveis com dados ruidosos (cresce, poda e otimiza); bom comparador para o MRE.
- **Ideia de melhoria:** juntar as três: busca exaustiva para regras curtas, RIPPER quando houver muitos atributos e ruído, Popper quando a regra precisar de relações; a metacognição escolhe qual usar.

## Descrição do Douglas

*[+] Ainda sem descrição. Espaço para você acrescentar o contexto.*

## Próximos passos (processo geral)
1. Pesquisa completa (net + GitHub) e mimetismo das ferramentas.
2. Desenho da arquitetura detalhada nesta pasta.
3. Bancadas de ataque (50 mil/15 agentes; 1 milhão de cenários; 100 mil/30 agentes) ou as do projeto.
4. Revisão final e entrega para teste do Douglas.
## MRE31
Ver LEIA_ME_V31.md para arquitetura incremental de evidências e restrições temporais.
