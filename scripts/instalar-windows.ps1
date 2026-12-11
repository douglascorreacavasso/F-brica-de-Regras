$ErrorActionPreference='Stop'
$exe=Join-Path $PSScriptRoot '..\downloads\Instalar-MRE-Windows-x64.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'Extraia o ZIP inteiro: instalador ausente.' }
& $exe @args
exit $LASTEXITCODE
