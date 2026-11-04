namespace Isbilir.Application.Features.WarrantyClaims;

public record RuleCheck(string Rule, bool Passed, string Detail);

/// <summary>
/// Garanti kontrolünün KESİN kuralları (1. katman). Bunlar yoruma açık değildir; LLM'e bırakılmaz.
/// Herhangi biri geçmezse öneri doğrudan "Rejected" olur ve LLM çağrılmaz (hem doğru hem ucuz).
/// </summary>
public static class WarrantyRules
{
    public static IReadOnlyList<RuleCheck> Evaluate(DateOnly soldAt, int warrantyMonths, DateOnly serviceDate,
        bool recordClosed, bool hasDiagnosis)
    {
        var end = Common.Warranty.EndDate(soldAt, warrantyMonths);
        return
        [
            new RuleCheck("sale_date", soldAt <= serviceDate,
                soldAt <= serviceDate ? $"Satış tarihi {soldAt:dd.MM.yyyy}." : "Servis tarihi satış tarihinden önce (veri hatası)."),
            new RuleCheck("warranty_period", serviceDate <= end,
                serviceDate <= end
                    ? $"Arıza tarihi ({serviceDate:dd.MM.yyyy}) garanti süresi içinde (bitiş {end:dd.MM.yyyy}, {warrantyMonths} ay)."
                    : $"Garanti süresi {end:dd.MM.yyyy} tarihinde dolmuş; arıza tarihi {serviceDate:dd.MM.yyyy}."),
            new RuleCheck("service_record", recordClosed && hasDiagnosis,
                recordClosed && hasDiagnosis ? "Servis kaydı kapanmış ve teşhis girilmiş." : "Servis kaydı kapanmadan / teşhis girilmeden garanti değerlendirilemez."),
        ];
    }
}
