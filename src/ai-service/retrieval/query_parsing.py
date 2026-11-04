"""Sorgudan yapılandırılmış bilgi çıkarma: hata kodları, makina modeli, tam metin ifadesi.

Bu fonksiyonlar veritabanına ya da LLM'e ihtiyaç duymaz; birim testleri kolaydır.
"""
from __future__ import annotations

import re

# "E-204", "e204", "E 204" gibi yazımları yakalar. Model kodları (X-300) da aynı biçimde.
CODE_PATTERN = re.compile(r"\b([A-Za-z])\s?-?\s?(\d{3})\b")
WORD_PATTERN = re.compile(r"\w+", re.UNICODE)

# Aramada anlam taşımayan sık Türkçe kelimeler
STOPWORDS = {
    "ve", "ile", "bir", "bu", "şu", "için", "ne", "nasıl", "neden", "mi", "mı", "mu", "mü",
    "var", "yok", "olan", "olarak", "gibi", "daha", "çok", "çıkıyor", "veriyor", "yapmalıyım",
    "yapmam", "lazım", "gerekiyor", "acaba", "merhaba", "makina", "makine", "makinamız", "makinada",
    "hatası", "hata", "kodu", "sorun", "var", "ama", "da", "de", "ki", "en", "o",
    # Soru kalıbı kelimeleri: her soruda geçer, ayırt edici değildir
    "sorunu", "sorunumuz", "kontrol", "etmeliyim", "etmeli", "etmem", "bakmalıyım", "bakmalı", "neye", "neler",
    "nedir", "nedenleri", "olası", "önce", "sonra", "zaman", "sıklıkla", "yapılmalı", "edelim", "lazım",
    "makinede", "makinesinde", "makinemiz", "makinamızda",
}

# Önek düzeyinde de elenir: "makin*" her kılavuz parçasının başlığında ("... Makinası Servis Kılavuzu")
# geçtiği için tüm parçalarla eşleşir ve sıralamayı bozar.
STOP_PREFIXES = {"makin", "maki", "servi", "kılav", "sorun", "kontr", "için", "hep", "sürek", "türlü"}


def normalize_codes(text: str) -> list[str]:
    """Metindeki 'harf + 3 rakam' kalıplarını standart biçime çevirir: e204 -> E-204."""
    found = []
    for letter, digits in CODE_PATTERN.findall(text):
        code = f"{letter.upper()}-{digits}"
        if code not in found:
            found.append(code)
    return found


def split_codes(text: str, model_codes: set[str], error_codes: set[str]) -> tuple[list[str], list[str]]:
    """Bulunan kodları bilinen model ve hata kodu listeleriyle karşılaştırıp ikiye ayırır.
    (P-200 bir model, P-201 bir hata kodu: aynı kalıp, farklı anlam. Ayrım bilinen listelerle yapılır.)"""
    codes = normalize_codes(text)
    return [c for c in codes if c in model_codes], [c for c in codes if c in error_codes]


DOC_NO_PATTERN = re.compile(r"\b[A-Za-z]{2}-\d{4}-\d{2}\b")   # bülten no: TB-2025-03, IT-2025-05
PART_NO_PATTERN = re.compile(r"\b[A-Za-z]{2}-\d{4}\b")           # parça no: HP-3001


def turkish_lower(text: str) -> str:
    """Python'un lower() fonksiyonu Türkçe bilmez: 'I' -> 'i' yapar, oysa doğrusu 'ı'."""
    return text.replace("I", "ı").replace("İ", "i").lower()


def stem_prefix(word: str) -> str:
    """Kelimenin baş kısmını alır (kesme yöntemi). Türkçe eklemeli bir dildir: ekler köke sondan
    eklenir (conta-sı, düşük-lüğ-ünde). Bu yüzden ilk 5 harf çoğu zaman kökü yakalar. Türkçe bilgi
    erişimi çalışmalarında "ilk 5 karakter" kesmesi bilinen ve iyi çalışan bir yöntemdir.
    Kısa kelimelerde 4 harfe iner (sırası -> sıra), çok kısalar olduğu gibi kalır."""
    if len(word) >= 7:
        return word[:5]
    if len(word) >= 5:
        return word[:4] if len(word) == 6 else word
    return word


def fulltext_query(text: str, extra_stop_prefixes: frozenset[str] = frozenset()) -> str | None:
    """SQL Server CONTAINSTABLE için arama ifadesi üretir.

    - Her anlamlı kelime için önek araması: "cont*" -> conta, contası, contayı.
      Neden FORMSOF(INFLECTIONAL) değil? SQL Server'ın Türkçe çekim eki çözümleyicisi (stemmer)
      bazı kurulumlarda FDHOST hatası (30053) veriyor; önek araması yalnızca kelime ayırıcıyı
      kullanır, her kurulumda çalışır ve Türkçe için en az onun kadar iyi sonuç verir.
    - Kodlar ("E-204", "HP-3001", "TB-2025-03") tırnak içinde ifade olarak aranır.
    - Terimler OR ile bağlanır; sıralamayı CONTAINSTABLE'ın RANK değeri yapar.
    - extra_stop_prefixes: arama katmanının verdiği ek elenecek önekler (model adlarındaki kelimeler).
      "Vidalı Kompresör" her X-100 parçasının başlığında geçer; aramaya katılırsa ayırt edici
      olmayan "Genel Bilgiler" bölümünü öne taşır. Model filtresi zaten ayrıca uygulanıyor.
    Kullanıcı girdisi tırnak ve özel karakterlerden arındırılır (sorgu enjeksiyonuna karşı).
    """
    terms: list[str] = []

    def add(term: str) -> None:
        if term not in terms:
            terms.append(term)

    for doc_no in DOC_NO_PATTERN.findall(text):
        add(f'"{doc_no.upper()}"')
    rest = DOC_NO_PATTERN.sub(" ", text)
    for code in normalize_codes(rest):
        add(f'"{code}"')
    for part_no in PART_NO_PATTERN.findall(rest):
        add(f'"{part_no.upper()}"')

    for word in WORD_PATTERN.findall(turkish_lower(rest)):
        if len(word) < 3 or word in STOPWORDS or word.isdigit() or any(ch.isdigit() for ch in word):
            continue
        clean = re.sub(r"[^\w]", "", word)
        prefix = stem_prefix(clean) if clean else ""
        if prefix and prefix not in STOP_PREFIXES and prefix not in extra_stop_prefixes:
            add(f'"{prefix}*"')

    return " OR ".join(terms) if terms else None
