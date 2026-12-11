param([switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Comando falhou: $LASTEXITCODE" } }
if (-not $SkipInstall) {
  python -m venv .venv
  Check-Exit
  $python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
  & $python -m pip install -r instalador/requirements-build.txt
  Check-Exit
} else { $python = 'python' }
& $python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaDeRegras --icon assets/icone.ico --add-data 'assets;assets' --paths PROGRAMA --collect-all soundfile --collect-all _soundfile_data PROGRAMA/desktop.py
Check-Exit
$exe = Join-Path (Get-Location) 'dist\FabricaDeRegras\FabricaDeRegras.exe'
$report = Join-Path (Get-Location) 'dist\smoke-build.json'
Remove-Item $report -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $exe -ArgumentList @('--self-test', ('"' + $report + '"')) -PassThru
if (-not $p.WaitForExit(180000)) { $p.Kill(); throw 'Timeout no smoke test do executável' }
if ($p.ExitCode -ne 0 -or -not (Test-Path $report)) { throw 'Smoke test do executável falhou' }
if (-not (Get-Content $report -Raw | ConvertFrom-Json).ok) { throw 'Smoke test sem aprovação' }
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if ($iscc) { $compiler = $iscc.Source } else { $compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe' }
if (-not (Test-Path $compiler)) { throw 'Instale Inno Setup 6 antes de compilar.' }
& $compiler instalador/setup.iss
Check-Exit
$installer = Join-Path (Get-Location) 'releases\FabricaDeRegras-Setup-x64.exe'
if (-not (Test-Path $installer)) { throw 'Instalador não gerado' }
$hash = (Get-FileHash $installer -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -Path 'releases/SHA256SUMS.txt' -Encoding ascii -Value "$hash  FabricaDeRegras-Setup-x64.exe"
Write-Host "Instalador produzido em $installer"
