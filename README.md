# Fábrica de Regras — MRE 31.2.0

![Identidade visual](assets/icone.png)

**Idealização, desenvolvimento e responsabilidade do projeto: Douglas Corrêa Cavasso.**  
**Contato:** [douglas.cavasso@opet.edu.br](mailto:douglas.cavasso@opet.edu.br).  
Projeto independente de engenharia de conhecimento, concebido para futura integração com a memória e o grafo do NERAEL. Desenvolvimento assistido por ferramentas de IA; referências e componentes históricos preservados.

## O que é e para que serve

A Fábrica de Regras identifica padrões, induz hipóteses lógicas, avalia condições, encontra relações e restrições temporais e organiza candidatos a conhecimento em um banco local. O objetivo é transformar dados heterogêneos em regras explicáveis e reutilizáveis, com evidências e governança, para programas próprios ou para a memória do NERAEL. Não precisa do NERAEL, de servidor remoto nem de conta para executar a análise local. O programa não executa automaticamente as regras descobertas no NERAEL. Uma regularidade observada não prova causalidade nem validade universal.

## Download e instalação

Abra [a página inicial](index.html) e [a página de instalação](instalacao.html). Na versão publicada, use **Releases** do repositório e procure `FabricaDeRegras-Setup-x64.exe` e `SHA256SUMS.txt`. A automação está pronta, mas este pacote de código-fonte **não contém o instalador compilado**. O mantenedor precisa executar o workflow Windows antes de anunciar o download. Não é necessário Python na máquina do usuário final quando o instalador validado estiver publicado.

Windows 10/11 x64 (homologação real pendente), instalação por usuário, menu Iniciar e atalho opcional. O instalador ainda não possui assinatura digital. Confira a procedência e o hash; não desative proteções de segurança. A instalação e desinstalação não apagam a base do usuário, localizada em `%USERPROFILE%\.fabrica_regras\regras.sqlite`.

### Executar a partir do código (alternativa de desenvolvimento)

Requer Python 3.10+ (recomendado 3.11 x64) e Tk. No Windows, execute `INSTALAR_DEPENDENCIAS.bat` e `ABRIR_FABRICA.bat`. No Linux, instale as dependências e Tk do sistema e execute `sh abrir_fabrica.sh`. Consulte [instalação e uso](docs/USO.md).

### Publicar o executável

Consulte [publicação no GitHub](docs/GITHUB.md). O workflow **Windows — validar e gerar instalador** compila em runner Windows, executa regressões, verifica mídia e Tk dentro do pacote congelado, instala e desinstala silenciosamente em diretório temporário, produz hash e disponibiliza artefato. A publicação de Release é opcional (ou acionada pela tag `v31.2.0`); falha em qualquer teste impede a etapa de release.

## Capacidades atuais

| Dados | Resultado possível |
|---|---|
| TXT, MD, LOG | Condicionais explícitas e hipóteses textuais |
| CSV, JSON, JSONL | Regularidades estruturais, indução proposicional e numérica quando aplicável |
| JSON de grafo | Integridade de identidade e arestas, composição de relações e alcance |
| Eventos estruturados | Sucessões por caso, resposta e precedência |
| PNG, JPEG, BMP, WebP | Perfil técnico e estatísticas visuais |
| WAV, FLAC, MP3, OGG | Metadados e amostra acústica (decodificação conforme codec) |
| MP4, AVI, MOV, MKV, WebM | Metadados e mudanças visuais em até 12 quadros (conforme codec) |

O aplicativo abre diretamente em **Analisar arquivos**, com biblioteca, histórico e visão geral na lateral. **Como funciona?** e **Modo aula** são dois botões independentes no cabeçalho, inteiramente opcionais. **Voltar ao programa** retorna à área de trabalho anterior sem apagar a sessão. O laboratório contém oito cenários sintéticos executáveis, comparação esperada/real, avaliação humana e exportação de relatório separado da base real. Os motores MRE, MFO, MRC, MCR e metacognição são preservados; nem todas as funções de biblioteca estão expostas na interface. A análise de imagem, áudio e vídeo é técnica/amostral, não compreensão semântica profunda. Não há fusão semântica multimodal completa, integração operacional com NERAEL ou descoberta causal comprovada.

## Fluxo e segurança dos dados

Identificação → extração de características → indução e validação → candidatos com evidências → SQLite → exportação `nerael.rules.candidates/1`. O campo `autorizacao_automatica` é falso. A base guarda resultados e referências de origem; exportações podem revelar informações presentes nos arquivos analisados. Não publique dados reais sem revisão. O software limita o tamanho de arquivo a 64 MiB e conjuntos tabulares a até 10 mil registros conforme o caminho de ingestão; outros limites e avisos estão na documentação histórica.

## Estrutura

```text
index.html / instalacao.html   Portal e guia de download
README.md                     Entrada da documentação
PROGRAMA/                     Motores, interface, testes, resultados
assets/                       Identidade visual SVG, PNG, ICO e site
instalador/                   Inno Setup e dependências de build
scripts/                      Compilação e testes Windows
.github/workflows/            Automação de build e publicação
exemplos/                     Dados sintéticos para começar
docs/                         Uso, arquitetura, publicação e histórico
original_mcr/                 Componente recuperado, histórico preservado
ORIGINAL_INTEGRAL/            Backup integral privado (ignorado pelo Git)
```

## Validação e evolução

A MRE 31 registrou 100.000 ciclos, 17 verificadores programáticos por ciclo, 1.700.000 verificações aprovadas e 56 testes unitários/de integração aprovados. São registros da versão anterior, não certificação de ausência de bugs nem agentes LLM independentes. A atualização 31.2.0 prioriza o trabalho real ao abrir, separa ajuda e aula sob demanda e melhora o design e o painel redimensionável; motores centrais e identidade da barra de tarefas preservados. Veja [validação](docs/VALIDACAO.md) e [histórico MRE 31](docs/historico/LEIA_ME_V31.md).

## Documentação

- [Guia passo a passo do beta tester](docs/BETA_TESTER.md)
- [Uso, formatos, exemplos e recuperação](docs/USO.md)
- [Arquitetura, integração e limitações](docs/ARQUITETURA.md)
- [Publicação e instalador Windows](docs/GITHUB.md)
- [Validação e reprodução](docs/VALIDACAO.md)
- [Histórico e pesquisa](docs/historico/LEIA_ME_V31.md)
- [Autoria e direitos](DIREITOS.md)

Não foi selecionada licença de distribuição do código pelo autor. A publicação do repositório não equivale a autorização irrestrita de uso ou redistribuição. Confira as licenças dos componentes de terceiros antes de tornar o projeto público.
