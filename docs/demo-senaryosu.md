# 3 dakikalık demo videosu

Kayıt: 1440×900 tarayıcı, OBS ya da Windows `Win+Alt+R`. Önce `.\start.cmd`, tarayıcıda iki profil
(teknisyen ve yönetici) açık olsun. Sesli anlatım Türkçe, ekranda altyazı.

| Süre | Ekran | Anlatım |
|---|---|---|
| 0:00–0:20 | Panel (yönetici) | "Bir makine üreticisinin servis ekibi her gün yüzlerce talep alıyor. İşbilir bu talepleri okur, teknisyene kaynaklı teşhis verir, yöneticiyi erken uyarır." Saha uyarısı şeridini göster. |
| 0:20–0:50 | Talepler | Sınıflandırılmamış bir e-posta seç, "Sınıflandır". Kategori, hata kodu, seri no ve ekip gelir. "Öncelik ve ekip LLM'den değil, şirket kurallarından." KVKK notunu göster (telefon maskelendi). |
| 0:50–1:40 | Teşhis asistanı (teknisyen) | "E-204 hatası, pres basınç tutmuyor" yaz. Kılavuz atıfları [S1], benzer vakalar, teşhis dağılımı, gerekli parça. "Parça siparişi ver" de; onaya düştüğünü göster. |
| 1:40–2:00 | Bayi kullanıcısı | Başka bayinin makinesini sor: "Makine bulunamadı". "Yetki SQL'in içinde; LLM görmediği veriyi anlatamaz." |
| 2:00–2:25 | Garanti (uzman) | AI ön değerlendirme: 1. katman kesin kurallar, 2. katman AI önerisi ve gerekçe. Kararı uzman verir. |
| 2:25–2:45 | Analiz (yönetici) | "X-300 hidrolik pompa arızaları hangi partide arttı?" → P-2025-07. "SQL göster": yalnızca view, yalnızca SELECT. |
| 2:45–3:00 | README ölçüm tablosu + AI kullanımı | "0 yetki sızıntısı, 0 onaysız işlem; talep başına 0.08 sent. Kod ve ölçümler GitHub'da." |

İpuçları: asistan cevabı ~7 sn sürer, videoda bu kısmı 2× hızlandırın. Gerçek kişi verisi yok; tüm müşteriler sentetik.
