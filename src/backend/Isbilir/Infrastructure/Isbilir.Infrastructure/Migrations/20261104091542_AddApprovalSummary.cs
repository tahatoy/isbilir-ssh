using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace Isbilir.Infrastructure.Migrations
{
    /// <inheritdoc />
    public partial class AddApprovalSummary : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "Summary",
                table: "ApprovalRequests",
                type: "nvarchar(300)",
                maxLength: 300,
                nullable: false,
                defaultValue: "");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "Summary",
                table: "ApprovalRequests");
        }
    }
}
