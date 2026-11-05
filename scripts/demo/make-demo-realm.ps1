<#
.SYNOPSIS
  Canlı demo için Keycloak realm dosyasını hazırlar: deploy\keycloak\isbilir-realm.json
  - isbilir-web istemcisine demo adresini ekler (${DEMO_URL} yer tutucusu; Keycloak açılışta DEMO_URL ile doldurur)
  - Yalnızca demo.* kullanıcılarını bırakır (diğer seed kullanıcıları canlıda gereksiz)
  - -DemoPassword verilirse demo kullanıcılarının şifresini değiştirir (yerel şifreyi canlıya taşımayın)
  Çıktı git'e girmez (deploy/keycloak/*.json).
#>
param([string]$DemoPassword)
$ErrorActionPreference = "Stop"
$root = Resolve-Path "$PSScriptRoot\..\.."
$src = Join-Path $root "infra\keycloak\import\isbilir-realm.json"
$realm = Get-Content $src -Raw -Encoding utf8 | ConvertFrom-Json
foreach ($c in $realm.clients | Where-Object { $_.clientId -eq "isbilir-web" }) {
    $c.redirectUris = @('${DEMO_URL}/*')
    $c.webOrigins = @('${DEMO_URL}')
    if ($c.PSObject.Properties.Name -contains "attributes" -and $c.attributes) {
        $c.attributes | Add-Member -Force -NotePropertyName "post.logout.redirect.uris" -NotePropertyValue '${DEMO_URL}/*'
    }
}
$realm.users = @($realm.users | Where-Object { $_.username -like "demo.*" })
if ($DemoPassword) {
    foreach ($u in $realm.users) { $u.credentials = @(@{ type = "password"; value = $DemoPassword; temporary = $false }) }
}
$out = Join-Path $root "deploy\keycloak"
New-Item -ItemType Directory -Force $out | Out-Null
$realm | ConvertTo-Json -Depth 50 | Set-Content -Encoding utf8 (Join-Path $out "isbilir-realm.json")
Write-Host "Hazır: deploy\keycloak\isbilir-realm.json ($($realm.users.Count) demo kullanıcısı)"
