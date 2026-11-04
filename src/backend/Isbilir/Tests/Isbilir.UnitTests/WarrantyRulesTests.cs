using Isbilir.Application.Features.WarrantyClaims;

namespace Isbilir.UnitTests;

public class WarrantyRulesTests
{
    private static readonly DateOnly Sold = new(2025, 1, 15);

    [Fact]
    public void Within_period_passes_all_rules() =>
        Assert.All(WarrantyRules.Evaluate(Sold, 24, new DateOnly(2026, 6, 1), true, true), r => Assert.True(r.Passed));

    [Fact]
    public void Last_day_of_warranty_is_still_covered() =>
        Assert.True(WarrantyRules.Evaluate(Sold, 24, new DateOnly(2027, 1, 15), true, true)
            .Single(r => r.Rule == "warranty_period").Passed);

    [Fact]
    public void Expired_warranty_fails_period_rule() =>
        Assert.False(WarrantyRules.Evaluate(Sold, 24, new DateOnly(2027, 1, 16), true, true)
            .Single(r => r.Rule == "warranty_period").Passed);

    [Fact]
    public void Open_record_without_diagnosis_cannot_be_assessed() =>
        Assert.False(WarrantyRules.Evaluate(Sold, 24, new DateOnly(2026, 6, 1), false, false)
            .Single(r => r.Rule == "service_record").Passed);
}
