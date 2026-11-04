# İşbilir SSH - çalışan Keycloak'ta isbilir-web client'ının izinli origin'lerini günceller (yalnızca yerel geliştirme).
# Neden: realm dosyası yalnızca ilk açılışta içe aktarılır; sonradan yapılan değişiklikler için admin API kullanılır.
# Kullanım: .\scripts\keycloak-web-origins.ps1            (varsayılan: http://localhost:5173)
param([string[]]$Origins = @("http://localhost:5173", "+"))

$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$envVars = @{}
Get-Content .env | Where-Object { $_ -match '^\s*[^#][^=]*=' } | ForEach-Object {
    $key, $value = $_ -split '=', 2
    $envVars[$key.Trim()] = $value.Trim()
}
$kc = $envVars['KEYCLOAK_URL']; $realm = $envVars['KEYCLOAK_REALM']

$admin = Invoke-RestMethod -Method Post -Uri "$kc/realms/master/protocol/openid-connect/token" `
    -ContentType "application/x-www-form-urlencoded" -Body @{
        grant_type = "password"; client_id = "admin-cli"
        username = $envVars['KC_BOOTSTRAP_ADMIN_USERNAME']; password = $envVars['KC_BOOTSTRAP_ADMIN_PASSWORD'] }
$headers = @{ Authorization = "Bearer $($admin.access_token)" }

$client = (Invoke-RestMethod -Uri "$kc/admin/realms/$realm/clients?clientId=isbilir-web" -Headers $headers)[0]
$client.webOrigins = $Origins
Invoke-RestMethod -Method Put -Uri "$kc/admin/realms/$realm/clients/$($client.id)" -Headers $headers `
    -ContentType "application/json" -Body ($client | ConvertTo-Json -Depth 20) | Out-Null
Write-Host "isbilir-web webOrigins: $($Origins -join ', ')" -ForegroundColor Green
