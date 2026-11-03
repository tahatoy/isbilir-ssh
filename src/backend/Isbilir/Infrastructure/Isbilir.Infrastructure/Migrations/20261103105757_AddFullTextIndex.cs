using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace Isbilir.Infrastructure.Migrations
{
    /// <summary>
    /// DocumentChunks tablosu için Türkçe tam metin (full-text) index'i.
    /// EF Core full-text index'i modelden üretemediği için bu migration elle yazılmıştır.
    /// </summary>
    public partial class AddFullTextIndex : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // 1) Katalog: full-text index'lerin mantıksal kabı. Tekrar çalıştırılırsa hata vermesin diye kontrol var.
            migrationBuilder.Sql(
                """
                IF NOT EXISTS (SELECT 1 FROM sys.fulltext_catalogs WHERE name = 'IsbilirCatalog')
                    CREATE FULLTEXT CATALOG IsbilirCatalog;
                """,
                suppressTransaction: true);

            // 2) Index: Content ve SectionPath kolonları, Türkçe (LCID 1055) kelime ayırıcı ve kök bulma ile.
            //    KEY INDEX: tablonun tek kolonlu, benzersiz, boş olamayan index'i (primary key).
            //    CHANGE_TRACKING AUTO: satır eklenip güncellendikçe index arka planda kendiliğinden güncellenir.
            migrationBuilder.Sql(
                """
                CREATE FULLTEXT INDEX ON dbo.DocumentChunks
                (
                    Content     LANGUAGE 1055,
                    SectionPath LANGUAGE 1055
                )
                KEY INDEX PK_DocumentChunks
                ON IsbilirCatalog
                WITH CHANGE_TRACKING AUTO;
                """,
                suppressTransaction: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Up'ın tersi, ters sırayla: önce index, sonra katalog.
            migrationBuilder.Sql(
                """
                IF EXISTS (SELECT 1 FROM sys.fulltext_indexes WHERE object_id = OBJECT_ID('dbo.DocumentChunks'))
                    DROP FULLTEXT INDEX ON dbo.DocumentChunks;
                """,
                suppressTransaction: true);

            migrationBuilder.Sql(
                """
                IF EXISTS (SELECT 1 FROM sys.fulltext_catalogs WHERE name = 'IsbilirCatalog')
                    DROP FULLTEXT CATALOG IsbilirCatalog;
                """,
                suppressTransaction: true);
        }
    }
}
