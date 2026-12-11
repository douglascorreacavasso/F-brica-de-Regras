@echo off
setlocal
cd /d "%~dp0"
set "SETUP=%~dp0Instalar_Windows.exe"
if not exist "%SETUP%" set "SETUP=%~dp0downloads\Instalar-MRE-Windows-x64.exe"
if not exist "%SETUP%" (
 echo ERRO: instalador ausente. Extraia o pacote inteiro; nenhum download ou Release sera aberto.
 pause
 exit /b 1
)
"%SETUP%" %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Falha. Log: %LOCALAPPDATA%\FabricaDeRegras\instalacao-local\instalacao.log
pause
exit /b %RESULT%
