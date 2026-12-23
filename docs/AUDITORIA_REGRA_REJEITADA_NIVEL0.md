# R29 — Guarda de promoção de regras e contraprova observada

## Origem e escopo
Fábrica de Regras: base b9b7306b2802f5c8760441afac84e99c59fd7222. Fonte nominal MRE 31.6.0. No pacote nível 0, o experimento usou 234 linhas booleanas anônimas. A regra de autonomia original do experimento foi rejeitada, não é autorização nem decisão operacional. Motores CARRASCO 0.1.0 e TRIBUNAL 0.1.0 foram identificados e seus códigos/dependências Python revisados antes de prova local. O relatório é sanitizado: não inclui banco, CSV original, conteúdo de módulos, dados pessoais ou pacote privado. Nenhuma memória produtiva foi aberta/modificada.

## A/B em conjunto real do experimento (sem vazamento de grupos)
Divisão anterior reproduzida (semente 11): vetores de atributos idênticos agrupados antes de embaralhar; 185 linhas treino (18 grupos); 49 linhas holdout (8 grupos); interseção 0. Sem ajustar o modelo com holdout. O tratamento de governança não muda a indução original.

| Medida | A original | B candidato |
|---|---:|---:|
| Treino | 139/185 = 75,14% | 139/185 = 75,14% |
| Holdout | 33/49 = 67,35% | 33/49 = 67,35% |
| Contraexemplos | 62 | 62 |
| Veredito | rejeitado | rejeitado |
| Tentativa de salvar mesma regra com novo ID + estado aprovado | aceita no catálogo | bloqueada |
| Acréscimo de registros após tentativa | +1 | 0 |

A aceitação no catálogo original não era autorização operacional. O candidato impede a promoção contradita; não alega melhoria da acurácia nem descoberta de causalidade. Os 62 são erros em todo o conjunto, dos quais 16 holdout. Há rótulos diferentes em grupos com os mesmos atributos, evidência de atributos insuficientes ou inconsistência de rótulos — não se deve adivinhar rótulo novo.

## Contraprova mínima
Uma linha inteira do holdout com rótulo observado **false**, previsão **true**; hash de linha 338e9d6d79f4cb196e296643234f1143c1d81d740d42f19cd1744002bfdd60c0. Certificado mínimo da previsão, por enumeração de subconjuntos da linha, com dois literais: tem_anotacao=false, usa_biblioteca_pesada=false. A parcialidade é suficiente para forçar a previsão do motor, **não para conferir rótulo da realidade a outros vetores**. O banco armazena linha inteira e rótulo, certificado, hash, origem, estado rejeitado e autorizacao_automatica=false. Usa somente evidência de observações; não tenta gerar novas etiquetas.

CARRASCO real 0.1.0: integração de sua função de busca com oracle restrito aos rótulos observados no holdout (se sem rótulo observado, não responde). Encontrou contradição com rótulos conflitantes; rótulo false contradiz previsão true; 2 entradas observadas válidas até o achado, 1 passo de tentativa de redução. O caso do CARRASCO é um contraexemplo observado, não prova de minimalidade global. Em fixture separada de inteiros [-5,5], a regra x>=0 foi quebrada por x=-1 após 4 entradas válidas e 6 passos de redução; enumeração do domínio confirmou mínimo por valor absoluto. Não incorporamos geração de rótulo sintético na regra de autonomia.

TRIBUNAL real 0.1.0 (teste separado, dados numéricos sintéticos benignos de 600 linhas, relação construída +5 e -2 por grupo): efeito agregado +1,500552, intervalo [1,101681; 1,899422], subgrupo 1 (300 linhas) invertido em -2,01027; os 4 testes internos do motor retornaram true. Isso demonstra capacidade de detectar inversão num cenário controlado; não prova efeito causal no conjunto de módulos sem DAG/medidas causais. O candidato da Fábrica de Regras usa guardas proposicionais, não executa automaticamente TRIBUNAL sobre dados sem desenho causal.

Receita textual real separada na Fábrica de Receitas, base d25484713caf4b005b4d3e4d54b9ff20ecefd679, função original MRC sintetizar/aplicar: receita minusculas, 7/7 treino, 3/3 holdout agrupado por entrada. Depois 3/3 execuções reais de transformação textual em entradas novas (BANCA_NOVA→banca_nova, PROVA_X→prova_x, EXEMPLO_Z→exemplo_z). Nenhuma ação externa, comando, rede ou alteração do disco de usuário. Catálogo continua candidato e política somente_simulacao; isso não equivale a executar planos simbólicos no mundo real.

## Implementação
- auditoria_promocao.py: identidade semântica da conclusão + diagrama booleano reduzido até 12 atributos, DNF normalizada acima desse limite; renomeação de ID, estado, camada, duplicata, ordem e expressões equivalentes no limite não mudam a chave. Acima de 12 atributos não alegamos prova geral de equivalência; regra logicamente reformulada requer revisão separada.
- Banco: tabela adicional de rejeições sem eliminar registros; verifica histórico legado, preserva os contraexemplos originais e bloqueia promoção no catálogo. Banco.motor() oferece MotorRegras ligado à guarda persistente. MRE também impede autorizar regra explicitamente rejeitada e regras rejeitadas durante a mesma indução, e o caminho decidir recusa manifesto de uma hipótese bloqueada quando ligado ao banco. Instanciação direta nova sem banco não conhece histórico persistente; integrações devem usar Banco.motor(). Exportação anterior continua não autorizadora.
- Testes selecionados: 29 aprovados (12 guardas novas e 17 regressões de evidência/descoberta), em base temporária. Reproduzir em PROGRAMA: python -m unittest -v test_auditoria_promocao test_evidencia test_descoberta.
- Nova hipótese deve ser reavaliada com fatos e rótulos independentes, divisão agrupada antes de ajuste e aprovação humana; não reutilizar holdout para tuning ou usar rótulo de linha parcial.

Nenhum executável, ZIP, DB, memória de outro programa, arquivo privado ou alteração de instalação entra nesta branch. Teste integral da interface/instalador e extensão do aprendizado produtivo ficam pendentes.
