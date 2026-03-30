@echo off
setlocal
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python(\\.exe)?$' -and $_.CommandLine -match 'visual-dashboard\\\\server.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Painel visual encerrado.
