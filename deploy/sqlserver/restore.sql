-- Yerel geliştirme veritabanının yedeğini demo sunucusunda açar ve uygulama login'ini oluşturur.
-- Mantıksal dosya adları export-db.ps1 tarafından yedeğin yanına yazılır (DATA_NAME, LOG_NAME).
RESTORE DATABASE [$(DB)] FROM DISK = '/backup/isbilir.bak' WITH
    MOVE '$(DATA_NAME)' TO '/var/opt/mssql/data/$(DB).mdf',
    MOVE '$(LOG_NAME)' TO '/var/opt/mssql/data/$(DB)_log.ldf',
    REPLACE, RECOVERY;
GO
USE [$(DB)];
IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = 'isbilir_app')
    EXEC('CREATE LOGIN isbilir_app WITH PASSWORD = ''$(APP_PASSWORD)'', CHECK_POLICY = ON');
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'isbilir_app')
    CREATE USER isbilir_app FOR LOGIN isbilir_app;
-- Uygulama okur/yazar ama şema değiştiremez; text-to-SQL için analytics kullanıcısını taklit edebilir.
ALTER ROLE db_datareader ADD MEMBER isbilir_app;
ALTER ROLE db_datawriter ADD MEMBER isbilir_app;
GRANT IMPERSONATE ON USER::isbilir_analytics TO isbilir_app;
GO
