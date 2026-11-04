using System.Numerics;
using System.Text.RegularExpressions;

namespace Isbilir.Application.Common.Privacy;

/// <summary>
/// KVKK maskeleme: kişisel veri LLM'e gitmeden önce etiketle değiştirilir ([TELEFON_1] gibi), cevaptan sonra
/// geri açılır. Tanınanlar: TCKN (kontrol basamaklı), TR IBAN (mod-97), telefon, e-posta, adres (sezgisel).
/// Python servisindeki privacy/pii.py ile aynı kurallar. Bir örnek bir istek için kullanılır (scoped değil, new).
/// </summary>
public sealed partial class PiiMasker
{
    private readonly Dictionary<string, string> _tagToValue = new();
    private readonly Dictionary<string, string> _valueToTag = new();
    private readonly Dictionary<string, int> _counts = new();

    public IReadOnlyDictionary<string, int> Found => _counts;

    [GeneratedRegex(@"\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", RegexOptions.IgnoreCase)]
    private static partial Regex IbanPattern();

    [GeneratedRegex(@"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")]
    private static partial Regex EmailPattern();

    [GeneratedRegex(@"(?<!\d)([1-9]\d{10})(?!\d)")]
    private static partial Regex TcknPattern();

    [GeneratedRegex(@"(?<![\w-])(?:\+90[\s-]?|0[\s-]?)?\(?(?:5\d{2}|[2-4]\d{2})\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?![\w-])")]
    private static partial Regex PhonePattern();

    [GeneratedRegex(@"(?:\p{Lu}[\p{L}\d]*\s){1,3}(?:Mahallesi|Mah\.|Caddesi|Cad\.|Sokağı|Sokak|Sok\.|Sk\.|Bulvarı|Blv\.)(?:[\s,]+(?:[\p{L}\d.]+\s){0,3}?(?:Mahallesi|Mah\.|Caddesi|Cad\.|Sokağı|Sokak|Sok\.|Sk\.|Bulvarı|Blv\.))*(?:[\s,]*No\s*[:.]?\s*\d+[A-Za-z]?(?:\s*/\s*\d+)?)?(?:[\s,]*(?:D|Daire)\s*[:.]?\s*\d+)?")]
    private static partial Regex AddressPattern();

    public string Mask(string text)
    {
        if (string.IsNullOrEmpty(text)) return text;
        // Önce uzun ve özgül kalıplar: IBAN'ın içindeki rakamlar TCKN ya da telefon gibi görünebilir.
        text = IbanPattern().Replace(text, m => IsValidIban(m.Value) ? Tag("IBAN", m.Value) : m.Value);
        text = EmailPattern().Replace(text, m => Tag("EPOSTA", m.Value));
        text = TcknPattern().Replace(text, m => IsValidTckn(m.Groups[1].Value) ? Tag("TCKN", m.Groups[1].Value) : m.Value);
        text = PhonePattern().Replace(text, m => Tag("TELEFON", m.Value.Trim()));
        text = AddressPattern().Replace(text, m => Tag("ADRES", m.Value.Trim()));
        return text;
    }

    public string Unmask(string text)
    {
        if (string.IsNullOrEmpty(text)) return text;
        foreach (var (tag, value) in _tagToValue) text = text.Replace(tag, value);
        return text;
    }

    private string Tag(string kind, string value)
    {
        if (_valueToTag.TryGetValue(value, out var existing)) return existing;
        _counts[kind] = _counts.GetValueOrDefault(kind) + 1;
        var tag = $"[{kind}_{_counts[kind]}]";
        _tagToValue[tag] = value;
        _valueToTag[value] = tag;
        return tag;
    }

    public static bool IsValidTckn(string value)
    {
        if (value.Length != 11 || value[0] == '0' || !value.All(char.IsAsciiDigit)) return false;
        var d = value.Select(c => c - '0').ToArray();
        if (((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10 != d[9]) return false;
        return d.Take(10).Sum() % 10 == d[10];
    }

    public static bool IsValidIban(string value)
    {
        var compact = new string(value.Where(c => !char.IsWhiteSpace(c)).ToArray()).ToUpperInvariant();
        if (compact.Length != 26 || !compact.StartsWith("TR") || !compact[2..].All(char.IsAsciiDigit)) return false;
        var rearranged = compact[4..] + compact[..4];
        var numeric = string.Concat(rearranged.Select(c => char.IsLetter(c) ? (c - 'A' + 10).ToString() : c.ToString()));
        return BigInteger.Parse(numeric) % 97 == 1;
    }
}
