@echo off
setlocal
cd /d "%~dp0"
if not exist "downloads\Instalar-MRE-Windows-x64.exe" (
 echo Instalador ausente. Extraia todos os arquivos do ZIP.
 pause
 exit /b 1
)
"downloads\Instalar-MRE-Windows-x64.exe" --verify
set "RESULT=%ERRORLEVEL%"
pause
exit /b %RESULT%
