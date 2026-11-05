<#
.SYNOPSIS
  Canlı demo için yerel veritabanının yedeğini alır: deploy\backup\isbilir.bak + isbilir.names
  Seed, dokümanlar ve embedding'ler hazır gelir; sunucuda yeniden üretmek (ve embedding parası ödemek) gerekmez.
  Kullanım: .\scripts\demo\export-db.ps1 [-Database isbilir_dev_db]
#>
param([string]$Database = "isbilir_dev_db", [string]$Server = ".")
$ErrorActionPreference = "Stop"
$root = Resolve-Path "$PSScriptRoot\..\.."
$outDir = Join-Path $root "deploy\backup"
New-Item -ItemType Directory -Force $outDir | Out-Null
# SQL Server servis hesabı kullanıcının klasörüne yazamayabilir: önce SQL Server'ın kendi yedek klasörüne alınır.
$defaultDir = (sqlcmd -S $Server -E -h -1 -W -Q "SET NOCOUNT ON; SELECT CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS nvarchar(400))").Trim()
$tmp = Join-Path $defaultDir "isbilir-demo.bak"
sqlcmd -S $Server -E -b -Q "BACKUP DATABASE [$Database] TO DISK = N'$tmp' WITH COPY_ONLY, INIT, COMPRESSION, FORMAT"
if ($LASTEXITCODE -ne 0) { throw "BACKUP başarısız" }
Copy-Item $tmp (Join-Path $outDir "isbilir.bak") -Force
$names = sqlcmd -S $Server -E -d $Database -h -1 -W -Q "SET NOCOUNT ON; SELECT CASE type WHEN 0 THEN 'DATA_NAME=' ELSE 'LOG_NAME=' END + name FROM sys.database_files WHERE type IN (0,1)"
($names | Where-Object { $_ -match '=' }) -join "`n" | Set-Content -NoNewline -Encoding ascii (Join-Path $outDir "isbilir.names")
Write-Host "Yedek hazır: deploy\backup\isbilir.bak ($([math]::Round((Get-Item (Join-Path $outDir 'isbilir.bak')).Length / 1MB, 1)) MB)"
Write-Host "Sunucuya deploy\ klasörüyle birlikte kopyalayın. (deploy\backup git'e girmez)"
