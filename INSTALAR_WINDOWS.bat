@echo off
setlocal
cd /d "%~dp0"
if not exist "downloads\Instalar-MRE-Windows-x64.exe" (
 echo ERRO: instalador ausente. Extraia o ZIP inteiro antes de iniciar.
 pause
 exit /b 1
)
"downloads\Instalar-MRE-Windows-x64.exe" %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Falha. Log: %LOCALAPPDATA%\FabricaDeRegras\instalacao-local\instalacao.log
pause
exit /b %RESULT%
