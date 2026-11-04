# Geliştirme servislerini temiz şekilde yeniden başlatır: 5090 (API), 8765 (AI), 5173 (Vue) portlarını dinleyen
# dotnet / python / node süreçlerini durdurur (sahipsiz kalmış eski kopyalar dahil), sonra hepsini yeniden açar.
# Kullanım: powershell -ExecutionPolicy Bypass -File scripts\dev\restart-services.ps1
$ports = 5090, 8000, 8765, 5173
foreach ($port in $ports) {
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $proc = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        if ($proc -and $proc.ProcessName -in @("dotnet", "python", "node", "Isbilir.API")) {
            Write-Host "Port $port : $($proc.ProcessName) ($($proc.Id)) durduruluyor"
            Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
        }
    }
}
# Port listesinde görünmeyen sahipsiz kopyalar (uvicorn reloader/worker, eski API, vite) komut satırından bulunur.
Get-CimInstance Win32_Process | Where-Object {
    ($_.ExecutablePath -and $_.ExecutablePath -like "*isbilir-ssh\src\ai-service\.venv*") -or
    ($_.CommandLine -and ($_.CommandLine -like "*uvicorn*api.main*" -or $_.CommandLine -like "*--urls http://localhost:5090*"))
} | ForEach-Object {
    Write-Host "Sahipsiz süreç durduruluyor: $($_.ProcessId) $($_.Name)"
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
}
& "$PSScriptRoot\stop-services.cmd" | Out-Null
Start-Sleep -Seconds 2
& "$PSScriptRoot\start-services.cmd"
Write-Host "Servisler başlatıldı. Hazır olmaları ~30 sn sürer."
