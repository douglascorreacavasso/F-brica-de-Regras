@echo off
setlocal
set "APP=%LOCALAPPDATA%\FabricaDeRegras\instalacao-local\FabricaDeRegras.exe"
if not exist "%APP%" (
 echo Programa ainda nao instalado. Execute INSTALAR_WINDOWS.bat.
 pause
 exit /b 1
)
start "" "%APP%"
