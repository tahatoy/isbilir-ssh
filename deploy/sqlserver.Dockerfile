# SQL Server 2025 + Full-Text Search (Türkçe tam metin araması için gerekli; resmi imajda yok).
FROM mcr.microsoft.com/mssql/server:2025-latest
USER root
RUN apt-get update && apt-get install -y --no-install-recommends curl gnupg ca-certificates \
 && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft.gpg \
 && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/ubuntu/22.04/mssql-server-2025 jammy main" > /etc/apt/sources.list.d/mssql-server.list \
 && apt-get update && apt-get install -y --no-install-recommends mssql-server-fts \
 && rm -rf /var/lib/apt/lists/*
COPY deploy/sqlserver/ /opt/isbilir/
RUN chmod +x /opt/isbilir/*.sh
USER mssql
ENTRYPOINT ["/opt/isbilir/entrypoint.sh"]
