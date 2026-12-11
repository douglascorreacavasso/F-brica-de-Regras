@echo off
rem Compatibilidade com atalhos antigos: nenhuma instalacao global de Python ou pip.
call "%~dp0INSTALAR_WINDOWS.bat" %*
exit /b %ERRORLEVEL%
