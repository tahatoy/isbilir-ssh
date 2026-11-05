# ADR-0002: Ayrı vektör veritabanı yerine SQL Server 2025

**Durum:** Kabul edildi (Kasım 2026)

**Bağlam:** RAG için vektör araması, Türkçe tam metin ve iş verisiyle aynı yetki filtresi gerekiyor. Hedef kurumlar
çoğunlukla zaten SQL Server kullanıyor.

**Karar:** Embedding'ler `VECTOR(768)` sütununda, tam metin araması Türkçe full-text indeksiyle, ikisi aynı sorguda
yetki filtresiyle. Sonuçlar RRF ile birleştirilir.

**Sonuç:** Tek yedek, tek yetki modeli, tek bağlantı. Ölçüm: hybrid + rerank Recall@5 0.986, MRR 0.962. Bedeli:
milyonlarca vektörde ayrı ANN indeksi olan bir vektör veritabanı kadar hızlı değil; bu ölçekte (birkaç bin bölüm)
fark ölçülemedi. FORMSOF Türkçe'de hata verdiği için önek terimler kullanılıyor.
