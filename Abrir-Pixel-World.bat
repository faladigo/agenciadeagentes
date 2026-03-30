@echo off
setlocal
cd /d "%~dp0tools\openclaw-pixel-world"
start "OpenClaw Pixel World" cmd /k "npm run serve"
echo OpenClaw Pixel World iniciado.
echo Dashboard: http://localhost:3000
