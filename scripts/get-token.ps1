# İşbilir SSH - bir seed kullanıcısı için Keycloak'tan erişim token'ı alır (yalnızca yerel geliştirme).
# Kullanım:
#   .\scripts\get-token.ps1                      # demo.teknisyen
#   .\scripts\get-token.ps1 -Username demo.bayi
# Token panoya kopyalanır; Scalar'da ya da .http dosyasında "Bearer <token>" olarak kullan.
param(
    [string]$Username = "demo.teknisyen"
)

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

# .env dosyasını oku (KEY=VALUE satırları)
$envVars = @{}
Get-Content .env | Where-Object { $_ -match '^\s*[^#][^=]*=' } | ForEach-Object {
    $key, $value = $_ -split '=', 2
    $envVars[$key.Trim()] = $value.Trim()
}

$tokenUrl = "$($envVars['KEYCLOAK_URL'])/realms/$($envVars['KEYCLOAK_REALM'])/protocol/openid-connect/token"
$response = Invoke-RestMethod -Method Post -Uri $tokenUrl -ContentType "application/x-www-form-urlencoded" -Body @{
    grant_type = "password"
    client_id  = "isbilir-web"
    username   = $Username
    password   = $envVars['KEYCLOAK_DEMO_PASSWORD']
}

$response.access_token | Set-Clipboard
Write-Host "Token alındı ($Username), panoya kopyalandı. Geçerlilik: $([int]($response.expires_in / 60)) dk." -ForegroundColor Green
