$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$target = Join-Path ([System.IO.Path]::GetTempPath()) ('mre-install-' + [guid]::NewGuid().ToString())
$installer = Join-Path (Get-Location) 'releases\FabricaDeRegras-Setup-x64.exe'
function Run-Checked($file, $arguments, $timeout=180000) {
  $p = Start-Process -FilePath $file -ArgumentList $arguments -PassThru
  if (-not $p.WaitForExit($timeout)) { $p.Kill(); throw "Timeout: $file" }
  $p.Refresh()
  if ($null -eq $p.ExitCode -or $p.ExitCode -ne 0) { throw "Falha $($p.ExitCode): $file" }
}
$report = Join-Path (Get-Location) 'releases\smoke-instalado.json'
Remove-Item $report -ErrorAction SilentlyContinue
try {
  Run-Checked $installer @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',('/DIR="' + $target + '"'))
  Run-Checked (Join-Path $target 'FabricaDeRegras.exe') @('--self-test', ('"' + $report + '"'))
  if (-not (Test-Path $report) -or -not (Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json).ok) { throw 'Smoke test instalado falhou' }
  $native = (Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json).icone_nativo
  if (-not ($native.nativo -and $native.small -and $native.big -and $native.shell_readback -and $native.remapeamento_confirmado)) { throw 'Identidade nativa da janela ou Shell nao confirmada' }
} finally {
  $uninstaller = Join-Path $target 'unins000.exe'
  if (Test-Path $uninstaller) { Run-Checked $uninstaller @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') }
}
if (Test-Path (Join-Path $target 'FabricaDeRegras.exe')) { throw 'Desinstalação incompleta' }
Write-Host 'Instalação, smoke test e desinstalação aprovados.'
