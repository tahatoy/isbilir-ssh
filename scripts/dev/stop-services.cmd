@echo off
rem start-services.cmd ile baslatilan gelistirme sureclerini durdurur (pencere basligina gore).
for %%t in (isbilir-api-dev isbilir-ai-dev isbilir-web-dev) do taskkill /fi "WINDOWTITLE eq %%t*" /t /f >nul 2>&1
echo Gelistirme servisleri durduruldu.
