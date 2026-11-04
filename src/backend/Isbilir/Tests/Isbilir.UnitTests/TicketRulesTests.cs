using Isbilir.Application.Features.Tickets;
using Isbilir.Domain.Enums;

namespace Isbilir.UnitTests;

public class TicketRulesTests
{
    [Theory]
    [InlineData("seri no X300-2025-000001 arızalı", "X300-2025-000001")]
    [InlineData("makine x300-2025-000042", "X300-2025-000042")]
    [InlineData("H-500-2023-000037 tezgah", "H500-2023-000037")]
    public void FindSerials_normalizes(string text, string expected) =>
        Assert.Equal([expected], TicketRules.FindSerials(text));

    [Theory]
    [InlineData("E-204 hatası", "E-204")]
    [InlineData("ekranda e204 yazıyo", "E-204")]
    [InlineData("C 506 alarmı", "C-506")]
    public void FindCodes_handles_variants(string text, string expected) =>
        Assert.Contains(expected, TicketRules.FindCodes(text));

    [Fact]
    public void FindCodes_ignores_digits_inside_serial_numbers() =>
        Assert.DoesNotContain("X-300", TicketRules.FindCodes("seri no X300-2025-000001"));

    [Theory]
    [InlineData(TicketCategory.Malfunction, ErrorSeverity.Critical, TicketPriority.Low, TicketPriority.Urgent, "error_code_severity")]
    [InlineData(TicketCategory.Warranty, ErrorSeverity.Medium, TicketPriority.Urgent, TicketPriority.Normal, "error_code_severity")]
    [InlineData(TicketCategory.SparePart, null, TicketPriority.Urgent, TicketPriority.Normal, "category_rule")]
    [InlineData(TicketCategory.Complaint, null, TicketPriority.Low, TicketPriority.High, "category_rule")]
    [InlineData(TicketCategory.Malfunction, null, TicketPriority.High, TicketPriority.High, "llm_urgency")]
    public void DecidePriority_applies_procedure(TicketCategory category, ErrorSeverity? severity, TicketPriority llm,
        TicketPriority expected, string expectedSource)
    {
        var (priority, source) = TicketRules.DecidePriority(category, severity, llm);
        Assert.Equal(expected, priority);
        Assert.Equal(expectedSource, source);
    }

    [Fact]
    public void DecideTeam_routes_by_category_and_region()
    {
        Assert.Equal("Saha Servis - Ege", TicketRules.DecideTeam(TicketCategory.Malfunction, "Ege"));
        Assert.Equal("Saha Servis - Ege", TicketRules.DecideTeam(TicketCategory.Warranty, "Ege"));
        Assert.Equal(TicketRules.SparePartTeam, TicketRules.DecideTeam(TicketCategory.SparePart, "Ege"));
        Assert.Equal(TicketRules.CustomerRelationsTeam, TicketRules.DecideTeam(TicketCategory.Complaint, "Ege"));
    }

    [Fact]
    public void Unknown_llm_values_fall_back_safely()
    {
        Assert.Equal(TicketCategory.Other, TicketRules.ParseCategory("Bilinmeyen"));
        Assert.Equal(TicketPriority.Normal, TicketRules.ParseUrgency(null));
    }
}
