@echo off
rem La misma orden, para quien la lance desde PowerShell o desde cmd
cd /d "%~dp0"
set PYTHONUTF8=1
if /i "%~1"=="instala" ( powershell -NoProfile -ExecutionPolicy Bypass -File instalar.ps1 & exit /b )
if not exist .venv\Scripts\python.exe ( echo Este PC aun no esta listo. Primero:  .\maqueta.cmd instala & exit /b 1 )
.venv\Scripts\python.exe -B maqueta.py %*
