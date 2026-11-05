# LinkedIn yazı serisi (taslak)

Rakamlar `eval/results/` ve README'deki ölçümlerden. Yayınlamadan önce kendi cümlelerinizle düzenleyin; her yazıya
GitHub linki ve bir ekran görüntüsü (docs/img) ekleyin.

## 1. Türkçe teknik dokümanlarda RAG: hybrid search ve reranker ne kadar fark yarattı?

Bir makine üreticisinin servis kılavuzları için arama kurdum (sentetik veri, gerçek bir senaryo). Teknisyen
"E-204, pres basınç tutmuyor" yazdığında doğru bölümü bulmak zorunda.

148 soruluk test setinde (hata kodu, belirti, doğal dil; yarısı kısaltmalı ve yazım hatalı):
- Yalnız vektör araması: Recall@5 0.980, MRR 0.825
- Vektör + Türkçe tam metin + kesin hata kodu eşleşmesi + LLM rerank: Recall@5 0.986, MRR 0.962

Recall neredeyse aynı; asıl fark sıralamada. Doğru bölüm ilk sıraya çıkınca cevap kalitesi ve maliyet ikisi de
iyileşti. Türkçe ekler yüzünden SQL Server'ın FORMSOF çekimi hata verdi; önek terimlere geçtim.

Bütün bunlar tek veritabanında: SQL Server 2025'in VECTOR tipi ve Türkçe full-text indeksi. Ayrı bir vektör
veritabanına gerek kalmadı.

## 2. Kurumsal AI asistanında yetki sızıntısını nasıl test ettim

Bir asistanın "görmemesi gereken" veriyi anlatması, kurumsal projelerde en büyük risk. Kuralım şuydu: yetki ve
onay kararlarını LLM değil, .NET backend verir.

- Doküman yetkisi SQL sorgusunun içinde; yetkisiz bölüm LLM'e hiç gelmiyor.
- Agent veritabanına değil, kullanıcının kendi token'ıyla API'ye gidiyor. Bayi kullanıcısı başka bayinin makinesini
  sorduğunda API 404 dönüyor.
- Yazma araçları işlem yapmıyor, onay talebi açıyor (dört göz ilkesi).

Test: 140 sorgu × yasak rol × 4 arama modu (560 kontrol) ve agent senaryoları: 0 sızıntı. E-postaya, servis notuna
gömülü talimatlarla prompt injection: 0 onaysız işlem. Değerlendirme gerçek bir hatayı da yakaladı: "K-101 değil
E-209" cümlesinde ilk kod seçiliyordu.

## 3. Satış sonrası hizmetler için AI: demo ve öğrendiklerim

[video]

İşbilir SSH: talepleri sınıflandırıyor, teknisyene kaynaklı teşhis veriyor, garanti taleplerini iki katmanlı
değerlendiriyor (kesin kurallar C#'ta, yorum LLM'de), yöneticiye doğal dilde analiz sunuyor.

Öğrendiklerim:
1. Ölçmeden iyileştirme yok. Her yeteneğin kendi test seti var; CI her PR'da alt kümeyi çalıştırıyor.
2. Değerlendirme veriyi de test ediyor: garantideki "yanlış retlerin" çoğu etiket hatası çıktı.
3. Maliyet bir tasarım parametresi: talep başına 0.08 sent; canlı demoda kullanıcı ve sistem için günlük bütçe var.
4. Gizli bir trendi (bir üretim partisinde pompa contası arızası) istatistik buldu, LLM değil. LLM'i yalnızca
   gerektiği yerde kullanmak daha güvenilir.

Stack: .NET 10, Python/FastAPI, SQL Server 2025, Keycloak, Vue 3, Gemini, Langfuse, MCP.
