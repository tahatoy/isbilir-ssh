using Microsoft.Data.SqlTypes;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace Isbilir.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class AddServiceRecordCaseEmbedding : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<SqlVector<float>>(
                name: "CaseEmbedding",
                table: "ServiceRecords",
                type: "vector(768)",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "CaseEmbedding",
                table: "ServiceRecords");
        }
    }
}
