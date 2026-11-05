@echo off
rem Claude calistiricisi: task.cmd icindeki komutlari calistirir, ciktiyi logs\%RUNLOG% dosyasina yazar.
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
if "%RUNLOG%"=="" set RUNLOG=run20.log
cd /d "%~dp0..\..\src\ai-service"
echo === START %date% %time% > "%~dp0logs\%RUNLOG%"
call "%~dp0task.cmd" >> "%~dp0logs\%RUNLOG%" 2>&1
echo === END %date% %time% >> "%~dp0logs\%RUNLOG%"
