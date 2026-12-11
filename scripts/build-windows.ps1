param([switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Comando falhou: $LASTEXITCODE" } }
if (-not $SkipInstall) {
  python -X utf8 scripts/resolver_build.py
  Check-Exit
  $python = (Get-Content 'build/perfis/python.txt' -Raw -Encoding UTF8).Trim()
} else { $python = if ($env:MRE_BUILD_PYTHON) { $env:MRE_BUILD_PYTHON } else { 'python' } }
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
New-Item -ItemType Directory -Force releases | Out-Null
& $python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaDeRegras --icon assets/icone.ico --add-data 'assets;assets' --paths PROGRAMA --collect-all soundfile --collect-all _soundfile_data PROGRAMA/desktop.py
Check-Exit
$exe = Join-Path (Get-Location) 'dist\FabricaDeRegras\FabricaDeRegras.exe'
$report = Join-Path (Get-Location) 'dist\smoke-build.json'
Remove-Item $report -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $exe -ArgumentList @('--self-test', ('"' + $report + '"')) -PassThru
if (-not $p.WaitForExit(180000)) { $p.Kill(); throw 'Timeout no smoke test do executável' }
 $p.Refresh()
if ($null -eq $p.ExitCode -or $p.ExitCode -ne 0 -or -not (Test-Path $report)) { throw 'Smoke test do executável falhou' }
if (-not (Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json).ok) { throw 'Smoke test sem aprovação' }
$native = (Get-Content $report -Raw -Encoding UTF8 | ConvertFrom-Json).icone_nativo
if (-not ($native.nativo -and $native.small -and $native.big -and $native.shell_readback -and $native.remapeamento_confirmado)) { throw 'Identidade nativa da janela ou Shell nao confirmada' }
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if ($iscc) { $compiler = $iscc.Source } else { $compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe' }
if (-not (Test-Path $compiler)) { throw 'Instale Inno Setup 6 antes de compilar.' }
$version = (Get-Content VERSION -Raw -Encoding UTF8).Trim()
if ($version -notmatch '^\d+\.\d+\.\d+
Check-Exit
$installer = Join-Path (Get-Location) 'releases\FabricaDeRegras-Setup-x64.exe'
Compress-Archive -Path 'dist\FabricaDeRegras' -DestinationPath 'releases\FabricaDeRegras-Windows-x64-portable.zip' -Force
$portable = Join-Path ([IO.Path]::GetTempPath()) ('mre-portable-' + [guid]::NewGuid())
try {
 Expand-Archive 'releases\FabricaDeRegras-Windows-x64-portable.zip' $portable
 $r = Join-Path (Get-Location) 'releases\smoke-windows-portable.json'
 $proc = Start-Process (Join-Path $portable 'FabricaDeRegras\FabricaDeRegras.exe') -ArgumentList @('--self-test',('"'+$r+'"')) -PassThru
 if (-not $proc.WaitForExit(180000)) { $proc.Kill(); throw 'Timeout portable' }
 $proc.Refresh()
 if ($null -eq $proc.ExitCode -or $proc.ExitCode -ne 0 -or -not (Test-Path $r)) { throw 'Portable falhou' }
 if (-not (Get-Content $r -Raw -Encoding UTF8 | ConvertFrom-Json).ok) {throw 'Portable sem aprovacao'}
} finally { Remove-Item $portable -Recurse -Force -ErrorAction SilentlyContinue }
if (-not (Test-Path $installer)) { throw 'Instalador não gerado' }
$hash = (Get-FileHash $installer -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -Path 'releases/SHA256SUMS.txt' -Encoding ascii -Value "$hash  FabricaDeRegras-Setup-x64.exe"
Write-Host "Instalador produzido em $installer"
) { throw 'VERSION invalida' }
& $compiler "/DMyAppVersion=$version" instalador/setup.iss
Check-Exit
$installer = Join-Path (Get-Location) 'releases\FabricaDeRegras-Setup-x64.exe'
Compress-Archive -Path 'dist\FabricaDeRegras' -DestinationPath 'releases\FabricaDeRegras-Windows-x64-portable.zip' -Force
$portable = Join-Path ([IO.Path]::GetTempPath()) ('mre-portable-' + [guid]::NewGuid())
try {
 Expand-Archive 'releases\FabricaDeRegras-Windows-x64-portable.zip' $portable
 $r = Join-Path (Get-Location) 'releases\smoke-windows-portable.json'
 $proc = Start-Process (Join-Path $portable 'FabricaDeRegras\FabricaDeRegras.exe') -ArgumentList @('--self-test',('"'+$r+'"')) -PassThru
 if (-not $proc.WaitForExit(180000)) { $proc.Kill(); throw 'Timeout portable' }
 $proc.Refresh()
 if ($null -eq $proc.ExitCode -or $proc.ExitCode -ne 0 -or -not (Test-Path $r)) { throw 'Portable falhou' }
 if (-not (Get-Content $r -Raw -Encoding UTF8 | ConvertFrom-Json).ok) {throw 'Portable sem aprovacao'}
} finally { Remove-Item $portable -Recurse -Force -ErrorAction SilentlyContinue }
if (-not (Test-Path $installer)) { throw 'Instalador não gerado' }
$hash = (Get-FileHash $installer -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -Path 'releases/SHA256SUMS.txt' -Encoding ascii -Value "$hash  FabricaDeRegras-Setup-x64.exe"
Write-Host "Instalador produzido em $installer"
