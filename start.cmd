@echo off
rem Tum sistemi baslatir. Secenekler: -Migrate -Install -NoDocker -Open  (ayrinti: scripts\start.ps1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start.ps1" %*
if "%~1"=="" pause
