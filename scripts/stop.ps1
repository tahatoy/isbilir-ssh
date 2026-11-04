<#
.SYNOPSIS
  start.ps1 ile açılan her şeyi kapatır. -KeepDocker: Keycloak/Langfuse açık kalsın.
#>
param([switch]$KeepDocker)
Set-Location (Resolve-Path "$PSScriptRoot\..")
foreach ($port in 5090, 8765, 5173) {
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        if ($p -and $p.ProcessName -in @("dotnet", "python", "node", "Isbilir.API")) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    }
}
Get-CimInstance Win32_Process | Where-Object {
    ($_.ExecutablePath -and $_.ExecutablePath -like "*isbilir-ssh\src\ai-service\.venv*") -or
    ($_.CommandLine -and $_.CommandLine -like "*--urls http://localhost:5090*")
} | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
& "$PSScriptRoot\dev\stop-services.cmd" | Out-Null
Write-Host "API, AI servisi ve arayüz durduruldu."
if (-not $KeepDocker) { docker compose stop | Out-Null; Write-Host "Keycloak ve Langfuse durduruldu (veriler korunur)." }
