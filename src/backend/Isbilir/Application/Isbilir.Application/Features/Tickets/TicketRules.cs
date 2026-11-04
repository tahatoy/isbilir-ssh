using System.Text.RegularExpressions;
using Isbilir.Domain.Enums;

namespace Isbilir.Application.Features.Tickets;

/// <summary>
/// Talep yönlendirmesinin kesin kuralları. LLM metni anlar (kategori, hata kodu, aciliyet ipucu);
/// öncelik ve ekip ise şirket prosedüründeki kurallarla KODDA belirlenir. Böylece aynı talep her seferinde
/// aynı ekibe gider ve kural değişince prompt değil kod değişir (test edilebilir).
/// </summary>
public static partial class TicketRules
{
    public const string SparePartTeam = "Yedek Parça";
    public const string CustomerRelationsTeam = "Müşteri İlişkileri";
    public static string FieldServiceTeam(string region) => $"Saha Servis - {region}";

    [GeneratedRegex(@"\b([XHP])-?(\d{3})-(\d{4})-(\d{6})\b", RegexOptions.IgnoreCase)]
    private static partial Regex SerialPattern();

    [GeneratedRegex(@"\b([A-Za-z])\s?-?\s?(\d{3})\b")]
    private static partial Regex CodePattern();

    [GeneratedRegex(@"\b([A-Za-z]{2})-(\d{4})\b")]
    private static partial Regex PartPattern();

    /// <summary>Metindeki seri numaraları, standart biçimde (X300-2025-000001).</summary>
    public static IReadOnlyList<string> FindSerials(string text) =>
        SerialPattern().Matches(text)
            .Select(m => $"{m.Groups[1].Value.ToUpperInvariant()}{m.Groups[2].Value}-{m.Groups[3].Value}-{m.Groups[4].Value}")
            .Distinct().ToList();

    /// <summary>Metindeki "harf + 3 rakam" kodları (E-204, e204, E 204), standart biçimde.</summary>
    public static IReadOnlyList<string> FindCodes(string text) =>
        CodePattern().Matches(SerialPattern().Replace(text, " "))
            .Select(m => $"{m.Groups[1].Value.ToUpperInvariant()}-{m.Groups[2].Value}")
            .Distinct().ToList();

    public static IReadOnlyList<string> FindPartNumbers(string text) =>
        PartPattern().Matches(text).Select(m => $"{m.Groups[1].Value.ToUpperInvariant()}-{m.Groups[2].Value}").Distinct().ToList();

    public static TicketPriority PriorityFromSeverity(ErrorSeverity severity) => severity switch
    {
        ErrorSeverity.Low => TicketPriority.Low,
        ErrorSeverity.Medium => TicketPriority.Normal,
        ErrorSeverity.High => TicketPriority.High,
        ErrorSeverity.Critical => TicketPriority.Urgent,
        _ => TicketPriority.Normal,
    };

    /// <summary>
    /// Öncelik kuralı (talep yönetimi prosedürü):
    ///  - Arıza/garanti talebinde hata kodu biliniyorsa önceliği hata kodunun önem derecesi belirler.
    ///  - Yedek parça talepleri Normal, şikayetler High (müşteri ilişkileri SLA'sı).
    ///  - Diğer durumlarda LLM'in metinden çıkardığı aciliyet kullanılır.
    /// </summary>
    public static (TicketPriority Priority, string Source) DecidePriority(
        TicketCategory category, ErrorSeverity? severity, TicketPriority llmUrgency) => category switch
    {
        TicketCategory.SparePart => (TicketPriority.Normal, "category_rule"),
        TicketCategory.Complaint => (TicketPriority.High, "category_rule"),
        TicketCategory.Malfunction or TicketCategory.Warranty when severity is not null
            => (PriorityFromSeverity(severity.Value), "error_code_severity"),
        _ => (llmUrgency, "llm_urgency"),
    };

    public static string DecideTeam(TicketCategory category, string dealerRegion) => category switch
    {
        TicketCategory.Malfunction or TicketCategory.Warranty => FieldServiceTeam(dealerRegion),
        TicketCategory.SparePart => SparePartTeam,
        _ => CustomerRelationsTeam,
    };

    public static TicketCategory ParseCategory(string? value) =>
        Enum.TryParse<TicketCategory>(value, ignoreCase: true, out var c) ? c : TicketCategory.Other;

    public static TicketPriority ParseUrgency(string? value) =>
        Enum.TryParse<TicketPriority>(value, ignoreCase: true, out var p) ? p : TicketPriority.Normal;
}
