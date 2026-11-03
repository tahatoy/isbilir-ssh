# İşbilir SSH - seed verisini veritabanına yükler.
# Kullanım (repo kökünden ya da herhangi bir yerden):
#   .\scripts\seed.ps1            # veritabanı boşsa yükler
#   .\scripts\seed.ps1 -Reset     # mevcut veriyi silip yeniden yükler
param(
    [switch]$Reset
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

$python = "src/ai-service/.venv/Scripts/python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Python sanal ortamı bulunamadı ($python). Önce src/ai-service altında venv oluştur."
}

Write-Host "1/2 Katalog doğrulanıyor..." -ForegroundColor Cyan
& $python data/seed/validate_catalog.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "2/2 Veritabanına yükleniyor..." -ForegroundColor Cyan
$loaderArgs = @("data/seed/load_to_db.py")
if ($Reset) { $loaderArgs += "--reset" }
& $python @loaderArgs
exit $LASTEXITCODE
