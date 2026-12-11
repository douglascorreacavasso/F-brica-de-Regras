# Protocolo comum de instalação e aceitação — todas as fábricas

## Erros informados
- O trecho `versÃµes` é compatível com bytes UTF-8 lidos como outra codificação. A asserção exata da fábrica de fórmulas não foi fornecida; não é possível afirmar que seja a única causa. Definir UTF-8 explicitamente nas leituras e escritas, e no processo de compilação.
- O código de saída vazio do instalador Python não comprova qual foi a causa da falha. Não tratar ausência de código como êxito; esperar término, atualizar estado e validar o interpretador/ambiente real. Preferir empacotamento completo, sem instalar Python global no computador do usuário.

## Recuperação e limites
| Falha | Contorno | Aceitação |
|---|---|---|
| Wheel indisponível ou incompatível | Resolver outro perfil completo, em venv nova; depois outro Python suportado | pip check, regressão e autoteste |
| HTTP 429/5xx ou interrupção | Até 3 tentativas com espera; usar cache local oficial/offline quando disponível | Hash e execução |
| Pacote ausente | Recuperador tenta pacote nativo verificado (Windows/macOS) quando disponível | Instalação verificada; Mac requer ação humana |
| SHA errado, manifesto duplicado, arquivo local sem manifesto | Bloquear, não executar | Somente arquivo íntegro |
| Falta de permissão, disco, GUI ou biblioteca do sistema | Parar com log; manter versão anterior; corrigir causa antes de tentar novamente | Autoteste completo |
| Sistema/arquitetura sem suporte | Não baixar binário incompatível | Nova compilação e homologação nativas |
| Reprovação no runtime | Não publicar nem declarar sucesso; preservar base e versão anterior | Corrigir, reconstruir, repetir toda a suíte |

## Gate final de entrega (ainda não satisfeito)
Windows 10 e 11 x64; Ubuntu 22.04/24.04 x64 e outras distribuições explicitamente suportadas; macOS Intel/Apple Silicon. Em cada VM limpa: sem Python ou bibliotecas do projeto, usuário padrão, pasta com espaços e acentos, rede lenta/desconectada, hash errado, disco insuficiente, proxy, instalação anterior, atualização, reparo, reinstalação, reinício, teste offline, abertura e ícones, dados reais preservados, desinstalação, assinatura digital, teste de regressão e oito cenários. Não desativar proteções. Registrar versão do SO, arquitetura, artefato, SHA, logs, status e evidências; casos não executados ficam pendentes. A CI não cobre todos esses cenários de máquina limpa automaticamente nesta candidata.

## Evidências desta execução
58 testes de regressão; 8 cenários de laboratório; interface virtual; bootstrap Linux real com arquivo de teste contendo o código-fonte e runtime existente, SHA e dois autotestes; testes HTTP locais e 10.000 ciclos de 4 verificações de manifesto/caminhos (40.000 verificações); 16 combinações simuladas de seleção de perfis e um cenário com quatro tipos de falha. Nenhum pacote congelado novo foi compilado: PyInstaller não estava disponível no ambiente e a tentativa de instalar falhou por ausência de distribuição disponível. Windows/macOS não executados. Os testes de recuperação não equivalem a homologação do instalador final nem validam outras fábricas. Fontes: https://learn.microsoft.com/powershell/module/Microsoft.PowerShell.Management/Start-Process ; https://docs.python.org/3/using/windows.html ; https://pip.pypa.io/en/stable/topics/dependency-resolution/ ; https://pyinstaller.org/en/stable/usage.html .
