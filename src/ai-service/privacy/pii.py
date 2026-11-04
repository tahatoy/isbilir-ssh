"""Görev 4.1: KVKK maskeleme. Kişisel veri LLM'e gitmeden önce maskelenir, cevap kullanıcıya dönmeden önce açılır.

Tanınan veri türleri:
  TCKN    : 11 hane, kontrol basamakları doğrulanır (rastgele 11 haneli sayılar maskelenmez)
  IBAN    : TR + 24 hane, mod-97 doğrulaması
  TELEFON : +90 / 0 ile başlayan cep ve sabit hat numaraları (boşluk, tire, parantezli yazımlar)
  EPOSTA  : e-posta adresleri
  ADRES   : "Mahallesi / Cad. / Sok. / No:" kalıplarını içeren adres parçaları (sezgisel)

Maskeleme geri alınabilir: "[TELEFON_1]" gibi etiketler aynı istek içinde gerçek değere eşlenir. Eşleme yalnızca
bellekte, istek süresince tutulur; log'a ve LLM'e gitmez. C# tarafında aynı kurallar PiiMasker sınıfında.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_TCKN = re.compile(r"(?<!\d)([1-9]\d{10})(?!\d)")
_IBAN = re.compile(r"\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", re.IGNORECASE)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
# +90 532 123 45 67 | 0532 123 4567 | (0212) 555 44 33 | 5321234567
_PHONE = re.compile(
    r"(?<![\w-])(?:\+90[\s-]?|0[\s-]?)?\(?(?:5\d{2}|[2-4]\d{2})\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?![\w-])")
_ADDRESS = re.compile(
    r"(?:[A-ZÇĞİÖŞÜ][\wçğıöşüÇĞİÖŞÜ]*\s){1,3}"
    r"(?:Mahallesi|Mah\.|Caddesi|Cad\.|Sokağı|Sokak|Sok\.|Sk\.|Bulvarı|Blv\.)"
    r"(?:[\s,]+(?:[\wçğıöşüÇĞİÖŞÜ.]+\s){0,3}?(?:Mahallesi|Mah\.|Caddesi|Cad\.|Sokağı|Sokak|Sok\.|Sk\.|Bulvarı|Blv\.))*"
    r"(?:[\s,]*No\s*[:.]?\s*\d+[A-Za-z]?(?:\s*/\s*\d+)?)?"
    r"(?:[\s,]*(?:D|Daire)\s*[:.]?\s*\d+)?")


def is_valid_tckn(value: str) -> bool:
    if len(value) != 11 or not value.isdigit() or value[0] == "0":
        return False
    d = [int(c) for c in value]
    if ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10 != d[9]:
        return False
    return sum(d[:10]) % 10 == d[10]


def is_valid_iban(value: str) -> bool:
    compact = re.sub(r"\s", "", value).upper()
    if not re.fullmatch(r"TR\d{24}", compact):
        return False
    rearranged = compact[4:] + compact[:4]
    numeric = "".join(str(int(c, 36)) for c in rearranged)
    return int(numeric) % 97 == 1


@dataclass
class PiiMasker:
    """Bir istek boyunca kullanılan maskeleyici. Aynı değer her seferinde aynı etiketi alır."""
    mapping: dict[str, str] = field(default_factory=dict)       # etiket -> gerçek değer
    _reverse: dict[str, str] = field(default_factory=dict)      # gerçek değer -> etiket
    counts: dict[str, int] = field(default_factory=dict)

    def _tag(self, kind: str, value: str) -> str:
        if value in self._reverse:
            return self._reverse[value]
        self.counts[kind] = self.counts.get(kind, 0) + 1
        tag = f"[{kind}_{self.counts[kind]}]"
        self.mapping[tag], self._reverse[value] = value, tag
        return tag

    def mask(self, text: str | None) -> str | None:
        if not text:
            return text
        # Sıra önemli: IBAN içindeki rakamlar TCKN/telefon gibi görünebilir; önce uzun ve özgül kalıplar.
        text = _IBAN.sub(lambda m: self._tag("IBAN", m.group(0)) if is_valid_iban(m.group(0)) else m.group(0), text)
        text = _EMAIL.sub(lambda m: self._tag("EPOSTA", m.group(0)), text)
        text = _TCKN.sub(lambda m: self._tag("TCKN", m.group(1)) if is_valid_tckn(m.group(1)) else m.group(0), text)
        text = _PHONE.sub(lambda m: self._tag("TELEFON", m.group(0).strip()), text)
        text = _ADDRESS.sub(lambda m: self._tag("ADRES", m.group(0).strip()), text)
        return text

    def unmask(self, text: str | None) -> str | None:
        if not text or not self.mapping:
            return text
        for tag, value in self.mapping.items():
            text = text.replace(tag, value)
        return text

    @property
    def found(self) -> dict[str, int]:
        return dict(self.counts)


MASK_NOTE = ("Metinlerde [TELEFON_1], [EPOSTA_1], [TCKN_1], [IBAN_1], [ADRES_1] gibi etiketler KVKK gereği "
             "maskelenmiş kişisel verilerdir. Etiketleri olduğu gibi kullan; gerçek değeri tahmin etmeye çalışma.")
