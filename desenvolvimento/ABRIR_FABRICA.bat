@echo off
setlocal
cd /d "%~dp0.."
if exist "dist\FabricaDeRegras\FabricaDeRegras.exe" (
  start "" "%~dp0..\dist\FabricaDeRegras\FabricaDeRegras.exe"
  exit /b 0
)
echo Modo codigo-fonte. Para a versao instalada, abra Fabrica de Regras pelo menu Iniciar.
cd /d "%~dp0..\PROGRAMA"
where py >nul 2>nul
if errorlevel 1 (python desktop.py) else (py -3 desktop.py)
if errorlevel 1 pause
