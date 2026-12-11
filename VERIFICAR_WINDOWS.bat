@echo off
setlocal
cd /d "%~dp0"
set "SETUP=%~dp0Instalar_Windows.exe"
if not exist "%SETUP%" set "SETUP=%~dp0downloads\Instalar-MRE-Windows-x64.exe"
if not exist "%SETUP%" (
 echo Instalador ausente. Extraia o pacote inteiro.
 pause
 exit /b 1
)
"%SETUP%" --verify
set "RESULT=%ERRORLEVEL%"
pause
exit /b %RESULT%
