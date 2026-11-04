<#
.SYNOPSIS
  İşbilir SSH: tüm sistemi tek komutla ayağa kaldırır.

  1. Docker Desktop (kapalıysa açar) -> Keycloak (8081) + Langfuse (3000)   docker compose up -d
  2. SQL Server servisi (kapalıysa başlatmayı dener)
  3. Eski / sahipsiz kopyaları kapatır (5090, 8765, 5173 portları ve uvicorn süreçleri)
  4. .NET API'yi Release modunda derler (hata varsa burada durur), istenirse migration uygular
  5. API (5090), AI servisi (8765), Vue (5173) arka planda başlar; loglar scripts\dev\logs\
  6. Hepsi hazır olana kadar bekler, durum tablosunu yazar, istenirse tarayıcıyı açar

.EXAMPLE
  .\start.cmd                 # her şey
  .\start.cmd -Migrate        # önce bekleyen EF migration'larını uygula
  .\start.cmd -Install        # pip / npm bağımlılıklarını da kur (ilk kurulum, requirements değişince)
  .\start.cmd -NoDocker       # Keycloak/Langfuse zaten açıksa
  .\start.cmd -Open           # bitince tarayıcıda arayüzü aç
#>
param([switch]$Migrate, [switch]$Install, [switch]$NoDocker, [switch]$Open)

# Windows PowerShell 5.1: "Stop" iken native komutların stderr çıktısı hata sayılır; çıkış kodlarını elle kontrol ediyoruz.
$ErrorActionPreference = "Continue"
$root = Resolve-Path "$PSScriptRoot\.."
$logs = Join-Path $root "scripts\dev\logs"
New-Item -ItemType Directory -Force $logs | Out-Null
Set-Location $root

function Step($text) { Write-Host "`n== $text" -ForegroundColor Cyan }
function Ok($text)   { Write-Host "   OK  $text" -ForegroundColor Green }
function Warn($text) { Write-Host "   !!  $text" -ForegroundColor Yellow }
function Fail($text) { Write-Host "   XX  $text" -ForegroundColor Red; exit 1 }

function Test-Url($url) {
    try { $r = Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 3 -MaximumRedirection 0 -ErrorAction Stop; return $true }
    catch { return [bool]($_.Exception.Response -and [int]$_.Exception.Response.StatusCode -lt 500) }
}

if (-not (Test-Path ".env")) { Fail ".env yok. .env.example dosyasını .env olarak kopyalayıp doldurun." }

# ---------------------------------------------------------------- 1. Docker
if (-not $NoDocker) {
    Step "Docker (Keycloak, Langfuse)"
    docker info *> $null
    if ($LASTEXITCODE -ne 0) {
        $dd = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        if (-not (Test-Path $dd)) { Fail "Docker çalışmıyor ve Docker Desktop bulunamadı." }
        Write-Host "   Docker Desktop açılıyor..."
        Start-Process $dd
        $deadline = (Get-Date).AddMinutes(3)
        do { Start-Sleep 3; docker info *> $null } until ($LASTEXITCODE -eq 0 -or (Get-Date) -gt $deadline)
        if ($LASTEXITCODE -ne 0) { Fail "Docker 3 dakikada hazır olmadı." }
    }
    docker compose up -d 2>&1 | Out-File -Encoding utf8 (Join-Path $logs "docker.log")
    if ($LASTEXITCODE -ne 0) { Fail "docker compose up başarısız. Ayrıntı: scripts\dev\logs\docker.log" }
    Ok "konteynerler başlatıldı"
}

# ---------------------------------------------------------------- 2. SQL Server
Step "SQL Server"
$sql = Get-Service -Name "MSSQLSERVER", "MSSQL`$*" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $sql) { Warn "SQL Server servisi bulunamadı (farklı bir kurulum olabilir); devam ediliyor." }
elseif ($sql.Status -ne "Running") {
    try { Start-Service $sql.Name; Ok "$($sql.Name) başlatıldı" }
    catch { Fail "$($sql.Name) kapalı ve başlatılamadı (yönetici yetkisi gerekebilir): services.msc'den başlatın." }
} else { Ok "$($sql.Name) çalışıyor" }

# ---------------------------------------------------------------- 3. Eski kopyalar
Step "Eski süreçler kapatılıyor"
foreach ($port in 5090, 8765, 5173) {
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        if ($p -and $p.ProcessName -in @("dotnet", "python", "node", "Isbilir.API")) {
            Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue; Write-Host "   port $port : $($p.ProcessName) ($($p.Id))"
        }
    }
}
Get-CimInstance Win32_Process | Where-Object {
    ($_.ExecutablePath -and $_.ExecutablePath -like "*isbilir-ssh\src\ai-service\.venv*") -or
    ($_.CommandLine -and ($_.CommandLine -like "*uvicorn*api.main*" -or $_.CommandLine -like "*--urls http://localhost:5090*"))
} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
& "$PSScriptRoot\dev\stop-services.cmd" | Out-Null
Start-Sleep 1
Ok "temiz"

# ---------------------------------------------------------------- 4. Bağımlılıklar, derleme, migration
if (-not (Test-Path "src\ai-service\.venv\Scripts\python.exe")) {
    Step "Python sanal ortamı oluşturuluyor"
    py -3.11 -m venv src\ai-service\.venv; $Install = $true
}
if ($Install -or -not (Test-Path "src\web\node_modules")) {
    Step "Bağımlılıklar (pip, npm)"
    & src\ai-service\.venv\Scripts\python -m pip install -q -r src\ai-service\requirements.txt
    if ($LASTEXITCODE -ne 0) { Fail "pip install başarısız" }
    Push-Location src\web; npm install --silent; $code = $LASTEXITCODE; Pop-Location
    if ($code -ne 0) { Fail "npm install başarısız" }
    Ok "kuruldu"
}

Step ".NET API derleniyor (Release)"
$api = "src\backend\Isbilir\Presentation\Isbilir.API\Isbilir.API.csproj"
dotnet build $api -c Release -v q -nologo 2>&1 | Out-File -Encoding utf8 (Join-Path $logs "build.log")
if ($LASTEXITCODE -ne 0) {
    Get-Content (Join-Path $logs "build.log") | Select-String "error" | Select-Object -First 10 | ForEach-Object { Write-Host "   $_" -ForegroundColor Red }
    Fail "Derleme hatası. Tamamı: scripts\dev\logs\build.log"
}
Ok "derlendi"

if ($Migrate) {
    Step "EF migration"
    dotnet ef database update --configuration Release --no-build `
        -p src\backend\Isbilir\Infrastructure\Isbilir.Infrastructure -s src\backend\Isbilir\Presentation\Isbilir.API 2>&1 |
        Out-File -Encoding utf8 (Join-Path $logs "migrate.log")
    if ($LASTEXITCODE -ne 0) { Fail "Migration başarısız. Ayrıntı: scripts\dev\logs\migrate.log" }
    Ok "veritabanı güncel"
}

# ---------------------------------------------------------------- 5. Servisler
Step "API, AI servisi ve arayüz başlatılıyor"
& "$PSScriptRoot\dev\start-services.cmd"

# ---------------------------------------------------------------- 6. Hazır olma
Step "Hazır olmaları bekleniyor"
$checks = [ordered]@{
    "Keycloak   http://localhost:8081" = "http://127.0.0.1:8081/realms/isbilir"
    "Langfuse   http://localhost:3000" = "http://127.0.0.1:3000/api/public/health"
    "AI servisi http://localhost:8765" = "http://127.0.0.1:8765/health"
    "API        http://localhost:5090" = "http://127.0.0.1:5090/openapi/v1.json"
    "Arayüz     http://localhost:5173" = "http://localhost:5173/"   # Vite yalnızca IPv6 localhost (::1) dinler
}
$ready = @{}
$deadline = (Get-Date).AddSeconds(150)
while ($ready.Count -lt $checks.Count -and (Get-Date) -lt $deadline) {
    foreach ($k in $checks.Keys) { if (-not $ready[$k] -and (Test-Url $checks[$k])) { $ready[$k] = $true; Ok $k } }
    if ($ready.Count -lt $checks.Count) { Start-Sleep 2 }
}
$missing = $checks.Keys | Where-Object { -not $ready[$_] }
foreach ($k in $missing) { Warn "$k hazır değil" }

Write-Host ""
if ($missing) {
    Warn "Bazı servisler açılmadı. Loglar: scripts\dev\logs\ (api.log, ai.log, web.log, docker.log)"
} else {
    Write-Host "Hepsi hazır. Arayüz: http://localhost:5173   API dokümanı: http://localhost:5090/scalar" -ForegroundColor Green
    Write-Host "Demo kullanıcılar: demo.temsilci, demo.teknisyen, demo.bayi, demo.garanti, demo.yonetici"
    Write-Host "Durdurmak için: .\stop.cmd"
    if ($Open) { Start-Process "http://localhost:5173" }
}
