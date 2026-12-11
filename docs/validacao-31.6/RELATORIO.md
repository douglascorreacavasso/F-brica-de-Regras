# MRE 31.6.0 — correção da instalação Windows

## Defeito reproduzido na revisão do pacote
O BAT 31.5.0 terminava quando o executável não existia. O JavaScript encaminhava para uma Release com tag fixa inexistente. O pacote não permitia instalação direta. Nesta versão o BAT executa o PE real incluído e o portal usa o arquivo relativo, sem API nem Release. O teste HTTP local baixou integralmente o arquivo e conferiu SHA-256.

## Evidências reais
- Compilação cruzada do instalador PE32+ x64 e launcher GUI PE32+ x64; ambos com ícone próprio incorporado.
- Testes Go: recuperação HTTP local após duas falhas 503, rejeição de hash incorreto, extração e bloqueio de traversal, fallback entre perfis, limpeza de tentativas, preservação de estado ativo, rejeição de relatório incompleto, propagação de código de saída e timeout. As respostas de subprocessos no teste de fallback são simuladas; não equivalem a instalar dependências no Windows.
- Teste real com o conteúdo embutido no EXE extraído em Linux: 58 testes, autoteste multimodal, oito cenários e teste da interface real em Xvfb. Runtime Linux preexistente.
- Portal: seleção de plataforma sem rede, links locais existentes, download HTTP 200 e hash real.

## Fontes oficiais
- https://www.python.org/downloads/release/python-31317/ — instalador Windows x64 e hash SHA-256 fixado em `instalador/local/cmd/setup/main.go`.
- https://docs.python.org/3.13/using/windows.html — instalação não interativa e opções de runtime Tcl/Tk e pip.

## Bloqueios / não aprovado
Não existe Windows ou macOS executável neste ambiente. DNS para python.org também falhou aqui: o download oficial não foi exercitado ao vivo. O EXE foi construído, mas não executado no Windows. Não foi realizado teste de instalação em Windows limpo, validação do SmartScreen, assinatura digital, nem homologação de Linux/macOS com dependências ausentes. O instalador online depende de conectividade com python.org e PyPI; o launcher inicia o runtime instalado, não contém todas as bibliotecas congeladas. O workflow Windows testa caminho padrão e runtime privado quando executado pelo mantenedor; não foi executado aqui. Sem garantia universal de instalação.
