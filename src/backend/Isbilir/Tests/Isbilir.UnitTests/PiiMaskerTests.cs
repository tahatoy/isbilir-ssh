using Isbilir.Application.Common.Privacy;

namespace Isbilir.UnitTests;

public class PiiMaskerTests
{
    [Theory]
    [InlineData("10000000146", true)]
    [InlineData("12345678901", false)]
    [InlineData("01234567890", false)]
    public void Tckn_checksum(string value, bool valid) => Assert.Equal(valid, PiiMasker.IsValidTckn(value));

    [Fact]
    public void Iban_mod97()
    {
        Assert.True(PiiMasker.IsValidIban("TR33 0006 1005 1978 6457 8413 26"));
        Assert.False(PiiMasker.IsValidIban("TR33 0006 1005 1978 6457 8413 27"));
    }

    [Fact]
    public void Masks_and_restores_personal_data()
    {
        var masker = new PiiMasker();
        const string text = "TC 10000000146, tel 0532 123 45 67, ali@ornek.com.tr, IBAN TR330006100519786457841326, Atatürk Mahallesi Gül Sokak No: 12";
        var masked = masker.Mask(text);
        Assert.DoesNotContain("10000000146", masked);
        Assert.DoesNotContain("0532 123 45 67", masked);
        Assert.DoesNotContain("ali@ornek.com.tr", masked);
        Assert.DoesNotContain("TR3300", masked);
        Assert.DoesNotContain("Gül Sokak", masked);
        Assert.Equal(text, masker.Unmask(masked));
    }

    [Fact]
    public void Business_identifiers_are_not_masked()
    {
        const string text = "X300-2025-000001 seri nolu pres E-204 veriyor, HP-3001 lazım. Sipariş no 12345678901.";
        Assert.Equal(text, new PiiMasker().Mask(text));
    }
}
