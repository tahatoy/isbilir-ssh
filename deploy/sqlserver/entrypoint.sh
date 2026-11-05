#!/bin/bash
# SQL Server'ı başlatır; veritabanı yoksa /backup/isbilir.bak dosyasından geri yükler ve uygulama kullanıcısını açar.
set -e
/opt/mssql/bin/sqlservr &
pid=$!
SQLCMD=/opt/mssql-tools18/bin/sqlcmd
for i in $(seq 1 60); do
  $SQLCMD -C -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -Q "SELECT 1" >/dev/null 2>&1 && break
  sleep 2
done
exists=$($SQLCMD -C -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -h -1 -W -Q "SET NOCOUNT ON; SELECT COUNT(*) FROM sys.databases WHERE name='${DB_NAME:-isbilir}'")
if [ "$exists" = "0" ] && [ -f /backup/isbilir.bak ]; then
  echo "Veritabanı geri yükleniyor: /backup/isbilir.bak"
  # export-db.ps1'in yazdığı mantıksal dosya adları: DATA_NAME=..., LOG_NAME=...
  source /backup/isbilir.names
  $SQLCMD -C -b -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -v DB="${DB_NAME:-isbilir}" APP_PASSWORD="$APP_DB_PASSWORD" \
    DATA_NAME="$DATA_NAME" LOG_NAME="$LOG_NAME" -i /opt/isbilir/restore.sql
  echo "Geri yükleme tamamlandı."
fi
wait $pid
