@echo off
rem Gelistirme servislerini arka planda (simge durumunda) baslatir:
rem   .NET API  http://localhost:5090   (Visual Studio'nun 5080 portundaki API'sine dokunmaz)
rem   AI servisi http://localhost:8765  (--reload: Python kodu degisince kendini yeniden baslatir)
rem   Vue        http://localhost:5173
rem Kullanim: start-services.cmd [api|ai|web]   (parametresiz: hepsi). Loglar: scripts\dev\logs\
rem Start-Process kullanilir: arka plan sureci cagiranin dosya tutamaclarini devralmaz.
setlocal
cd /d "%~dp0..\.."
set ASPNETCORE_ENVIRONMENT=Development
set BACKEND_API_URL=http://localhost:5090
rem Vue bu API'ye baglansin (.env.local Visual Studio'nun 5080 API'sini gosterebilir; ortam degiskeni onceliklidir)
set VITE_API_URL=http://localhost:5090
set PYTHONIOENCODING=utf-8
set WHAT=%1
if "%WHAT%"=="" set WHAT=all

if "%WHAT%"=="all" goto api
if "%WHAT%"=="api" goto api
goto ai_check
:api
powershell -NoProfile -Command "Start-Process cmd -WindowStyle Hidden -ArgumentList '/c title isbilir-api-dev && dotnet run -c Release --project src\backend\Isbilir\Presentation\Isbilir.API\Isbilir.API.csproj --no-launch-profile --urls http://localhost:5090 > scripts\dev\logs\api.log 2>&1'"

:ai_check
if "%WHAT%"=="all" goto ai
if "%WHAT%"=="ai" goto ai
goto web_check
:ai
powershell -NoProfile -Command "Start-Process cmd -WindowStyle Hidden -WorkingDirectory src\ai-service -ArgumentList '/c title isbilir-ai-dev && .venv\Scripts\python -m uvicorn api.main:app --port 8765 --reload > ..\..\scripts\dev\logs\ai.log 2>&1'"

:web_check
if "%WHAT%"=="all" goto web
if "%WHAT%"=="web" goto web
goto end
:web
powershell -NoProfile -Command "Start-Process cmd -WindowStyle Hidden -WorkingDirectory src\web -ArgumentList '/c title isbilir-web-dev && npm run dev > ..\..\scripts\dev\logs\web.log 2>&1'"

:end
endlocal
