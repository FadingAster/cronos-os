@echo off
wsl.exe -d Ubuntu-24.04 --cd "%~dp0." -- bash iniciar-agl.sh
if errorlevel 1 pause
