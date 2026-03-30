@echo off
setlocal
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File "%~dp0scripts\sync-claude-agents.ps1" -BuildGuide
echo.
echo Atualizacao concluida.
pause
