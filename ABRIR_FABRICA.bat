@echo off
cd /d "%~dp0PROGRAMA"
where py >nul 2>nul
if errorlevel 1 (python fabrica.py) else (py -3 fabrica.py)
if errorlevel 1 pause
