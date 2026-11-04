@echo off
rem Claude calistiricisi: task.cmd icindeki komutlari calistirir, ciktiyi logs\run.log dosyasina yazar.
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
cd /d "%~dp0..\..\src\ai-service"
echo === START %date% %time% > "%~dp0logs\run.log"
call "%~dp0task.cmd" >> "%~dp0logs\run.log" 2>&1
echo === END %date% %time% >> "%~dp0logs\run.log"
