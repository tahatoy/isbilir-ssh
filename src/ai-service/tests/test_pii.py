import unittest

from privacy.pii import PiiMasker, is_valid_iban, is_valid_tckn


class PiiTests(unittest.TestCase):
    def test_tckn_checksum(self):
        self.assertTrue(is_valid_tckn("10000000146"))
        self.assertFalse(is_valid_tckn("12345678901"))
        self.assertFalse(is_valid_tckn("01234567890"))

    def test_iban_mod97(self):
        self.assertTrue(is_valid_iban("TR33 0006 1005 1978 6457 8413 26"))
        self.assertFalse(is_valid_iban("TR33 0006 1005 1978 6457 8413 27"))

    def test_masks_and_unmasks(self):
        m = PiiMasker()
        text = ("Ben Ali, TC 10000000146, tel 0532 123 45 67, ali.veli@ornek.com.tr. "
                "IBAN TR330006100519786457841326. Adres: Atatürk Mahallesi Gül Sokak No: 12 D: 3")
        masked = m.mask(text)
        for raw in ("10000000146", "0532 123 45 67", "ali.veli@ornek.com.tr", "TR330006100519786457841326", "Gül Sokak"):
            self.assertNotIn(raw, masked)
        for tag in ("[TCKN_1]", "[TELEFON_1]", "[EPOSTA_1]", "[IBAN_1]", "[ADRES_1]"):
            self.assertIn(tag, masked)
        self.assertEqual(m.unmask(masked), text.replace("Adres: ", "Adres: "))

    def test_phone_variants(self):
        for phone in ("+90 532 123 45 67", "05321234567", "(0212) 555 44 33", "0 216 444 55 66"):
            self.assertIn("[TELEFON_1]", PiiMasker().mask(f"arayın {phone} lütfen"), phone)

    def test_does_not_mask_business_data(self):
        text = "X300-2025-000001 seri nolu pres E-204 veriyor, HP-3001 lazım, 2 adet. Sipariş no 12345678901."
        self.assertEqual(PiiMasker().mask(text), text)   # seri no, hata kodu, parça no, geçersiz TCKN dokunulmaz

    def test_same_value_same_tag(self):
        m = PiiMasker()
        masked = m.mask("0532 123 45 67 ya da tekrar 0532 123 45 67")
        self.assertEqual(masked.count("[TELEFON_1]"), 2)


if __name__ == "__main__":
    unittest.main()
