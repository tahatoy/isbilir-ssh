---
title: Vidalı Kompresör 22 kW Servis Kılavuzu
doc_type: manual
model: X-100
allowed_roles:
- CustomerRep
- FieldTechnician
- DealerTechnician
- WarrantySpecialist
- SshManager
- SystemAdmin
version: '1.0'
generated_by: gemini-3.5-flash-lite
---

# Vidalı Kompresör 22 kW (X-100) Servis Kılavuzu

## 1. Genel Bilgiler

Anadolu Makina A.Ş. Vidalı Kompresör 22 kW (X-100), endüstriyel tesislerin basınçlı hava ihtiyacını karşılamak üzere tasarlanmıştır. Garanti süresi 24 aydır. 

Makinenin ana bileşenleri şunlardır:
- **Vida bloğu:** Havayı sıkıştıran temel mekanik ünitedir.
- **Ana motor:** Vida bloğunu ve sistemi tahrik eden 22 kW güç üreten motordur.
- **Emiş valfi:** Kompresöre giren hava miktarını ve akışını kontrol eder.
- **Yağ separatörü:** Basınçlı hava içerisindeki yağı ayrıştırarak sisteme temiz hava sağlar.
- **Yağ soğutucu:** Sıkıştırma esnasında ısınan kompresör yağını soğutur.
- **Kontrol ünitesi:** Makinenin çalışmasını, sensör verilerini ve emniyet fonksiyonlarını yönetir.
- **Tahrik kayışı:** Hareketi ana motordan vida bloğuna iletir.

## 2. Emniyet Kuralları

Servis, bakım veya onarım çalışmalarına başlamadan önce aşağıdaki zorunlu adımlar mutlaka uygulanmalıdır:
- Kompresörün ana elektrik beslemesini kesin ve şalteri kilitleyip etiketleyin (Kilitleme-Etiketleme / LOTO).
- Sistemde ve tankta kalibre edilmiş manometreden kontrol ederek basınç olmadığından emin olun ve sistemi tamamen deşarj edin (basınç boşaltma).
- Makine içindeki bileşenlerin (özellikle vida bloğu ve yağ soğutucu) tamamen soğumasını bekleyin.
- Çalışma alanında gerekli kişisel koruyucu donanımları (iş gözlüğü, eldiven vb.) kullanın.
- Yalnızca yetkili saha teknisyenleri müdahale edebilir.

## 3. Periyodik Bakım

| Periyot | Kontrol ve Bakım İşlemi | Parça Numarası / Referans |
| :--- | :--- | :--- |
| **Günlük** | Yağ seviyesini kontrol edin, gerekirse ekleyin. Kondens tahliyesini kontrol edin. | GN-9001 (Kompresör yağı), KP-1020 (Yağ seviye göstergesi), KP-1017 (Otomatik kondens tahliye valfi) |
| **Haftalık** | Hava emiş filtresini ve soğutucu radyatör yüzeyini kontrol edin, temizleyin. | KP-1001 (Hava emiş filtresi), KP-1008 (Yağ soğutucu radyatör) |
| **Aylık** | Tahrik kayışı gerginliğini ve durumunu kontrol edin. Emniyet valfini test edin. | KP-1010 (Tahrik kayışı seti), KP-1011 (Kayış gerdirme mekanizması), KP-1018 (Emniyet valfi 13 bar) |
| **Yıllık** | Kompresör yağını, hava filtresini, yağ filtresini ve yağ separatör elemanını değiştirin. Conta ve O-ring setini yenileyin. Hareketli mekanizmaları gresleyin. | GN-9001, GN-9003 (Endüstriyel gres), GN-9020 (Bakım kiti, genel), KP-1001, KP-1002 (Yağ filtresi), KP-1003 (Yağ separatör elemanı) |

## 4. Hata Kodları ve Arıza Giderme

Olasılık değerleri Anadolu Makina saha servis kayıtlarına dayanır. Kontrol adımlarına en olası nedenden başlayın.

### K-101: Basma sıcaklığı yüksek

**Önem derecesi:** Yüksek

**Belirtiler:** Kompresör çalışma sırasında yüksek basma sıcaklığı uyarısı vererek durur. Panelde sıcaklık değerinin normal sınırların üzerine çıktığı gözlemlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Yağ soğutucu radyatör kirli veya tıkalı | Olası (yaklaşık %35) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Yağ seviyesi düşük | Olası (yaklaşık %25) | GN-9001 (Kompresör yağı 5 L (sentetik)) |
| Termostatik yağ valfi arızası | Daha az olası (yaklaşık %20) | KP-1007 (Termostatik yağ valfi) |
| Soğutma fanı motoru arızası | Daha az olası (yaklaşık %20) | KP-1009 (Soğutma fanı motoru) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve kilitlenebilir şalteri kapatarak kilitleme-etiketleme (LOTO) uygulayın.
2. Sistem basıncını tamamen boşaltın.
3. Yağ soğutucu radyatörü kontrol edin, kirli veya tıkalı ise temizleyin.
4. Yağ seviyesini kontrol edin; düşükse GN-9001 Kompresör yağı 5 L (sentetik) ekleyin.
5. Termostatik yağ valfini ve KP-1007 Termostatik yağ valfi durumunu kontrol edin, arızalıysa değiştirin.
6. Soğutma fanı motorunu ve KP-1009 Soğutma fanı motoru bağlantılarını kontrol edin.

### K-102: Yağ basıncı düşük

**Önem derecesi:** Yüksek

**Belirtiler:** Cihaz yağ basıncı düşük alarmı ile çalışmayı durdurur. Basınç göstergesinde yağ basıncının kritik seviyenin altında olduğu görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Yağ filtresi tıkalı | En olası (yaklaşık %45) | KP-1002 (Yağ filtresi) |
| Yağ seviyesi düşük | Olası (yaklaşık %30) | GN-9001 (Kompresör yağı 5 L (sentetik)) |
| Yağ hortumunda kaçak | Olası (yaklaşık %25) | KP-1024 (Yağ hortumu takımı) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme (LOTO) prosedürünü uygulayın.
2. Basınçlı hava hattındaki basıncı sıfırlayın.
3. KP-1002 Yağ filtresi tıkalı mı diye kontrol edin, tıkalıysa yenisiyle değiştirin.
4. Yağ seviyesini kontrol edin, gerekirse GN-9001 Kompresör yağı 5 L (sentetik) ilave edin.
5. KP-1024 Yağ hortumu takımı üzerinde kaçak veya sızıntı olup olmadığını gözle kontrol edin ve gerekiyorsa sıkın veya değiştirin.

### K-103: Hava basıncı set değerine ulaşmıyor

**Önem derecesi:** Orta

**Belirtiler:** Kompresör çalıştığı halde hattan çekilen hava basıncı istenen set değerine ulaşmaz. Üretim hattında basınç düşüklüğü yaşanır.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Hava emiş filtresi tıkalı | Olası (yaklaşık %30) | KP-1001 (Hava emiş filtresi) |
| Emiş valfi tam açılmıyor | Olası (yaklaşık %30) | KP-1004 (Emiş valfi tamir takımı) |
| Hat üzerinde hava kaçağı | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Tahrik kayışı kayıyor | Daha az olası (yaklaşık %15) | KP-1010 (Tahrik kayışı seti) |

**Kontrol ve giderme adımları**

1. Kompresör enerjisini kesip LOTO uygulayın ve sistem basıncını boşaltın.
2. KP-1001 Hava emiş filtresini kontrol edin, tıkalı ise bakımını yapın veya değiştirin.
3. KP-1004 Emios valfi tamir takımı kullanarak emiş valfinin tam açılıp açılmadığını kontrol edin.
4. Hat üzerinde hava kaçağı olup olmadığını tesisatta kontrol edin.
5. KP-1010 Tahrik kayışı seti gerginliğini ve durumunu üretici değerine göre kontrol edin, kayma varsa ayarlayın veya değiştirin.

### K-104: Basınçlı havada yağ taşınması

**Önem derecesi:** Orta

**Belirtiler:** Basınçlı hava çıkışında veya hat filtrelerinde aşırı miktarda yağ tespit edilir. Havalı ekipmanlarda yağlanma görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Yağ separatör elemanı ömrünü doldurmuş | En olası (yaklaşık %60) | KP-1003 (Yağ separatör elemanı) |
| Yağ seviyesi fazla | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Minimum basınç valfi arızası | Daha az olası (yaklaşık %15) | KP-1006 (Minimum basınç valfi) |

**Kontrol ve giderme adımları**

1. Cihazın elektriğini kesin ve basıncı tamamen deşarj edin.
2. KP-1003 Yağ separatör elemanı ömrünü doldurmuş mu kontrol edin, gerekirse değiştirin.
3. Yağ seviye göstergesinden yağ seviyesini kontrol edin, fazla yağ varsa tahliye edin.
4. KP-1006 Minimum basınç valfi elemanını kontrol edin ve arızalı ise müdahale edin.

### K-105: Ana motor aşırı akım

**Önem derecesi:** Yüksek

**Belirtiler:** Ana motor aşırı akım hatası vererek durur. Şalter atabilir veya panelde aşırı akım ikazı görünür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Termik röle ayarı düşük veya röle arızalı | Olası (yaklaşık %30) | GN-9010 (Termik röle 25-32 A) |
| Motor rulmanı aşınmış | Olası (yaklaşık %30) | KP-1023 (Motor rulman seti) |
| Besleme geriliminde faz dengesizliği | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Yıldız-üçgen geçişinde kontaktör arızası | Daha az olası (yaklaşık %15) | KP-1015 (Yıldız-üçgen kontaktör seti) |

**Kontrol ve giderme adımları**

1. Ana elektrik enerjisini kesin ve LOTO uygulayın.
2. Besleme geriliminde faz dengesizliği olup olmadığını ölçerek kontrol edin.
3. GN-9010 Termik röle 25-32 A ayarlarını ve kontak durumunu kontrol edin, arızalıysa değiştirin.
4. KP-1023 Motor rulman seti aşınma durumunu mekanik olarak kontrol edin, gerekirse yenileyin.
5. KP-1015 Yıldız-üçgen kontaktör seti bileşenlerini kontrol edin ve arızalı kontakları yenileyin.

### K-106: Yıldız-üçgen geçiş hatası

**Önem derecesi:** Orta

**Belirtiler:** Kompresör yıldızdan üçgen çalışma moduna geçerken hata vererek durur. Geçiş esnasında aşırı ses veya ani duruş gözlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kontaktör kontakları yanmış | En olası (yaklaşık %60) | KP-1015 (Yıldız-üçgen kontaktör seti) |
| Zaman rölesi ayarı hatalı | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Enerjiyi kesin, kilitleme-etiketleme (LOTO) yapın ve basıncı boşaltın.
2. KP-1015 Yıldız-üçgen kontaktör seti kontaklarını inceleyin, yanmış veya yapışmış kontakt varsa seti değiştirin.
3. Zaman rölesi ayarını kontrol edin ve üretici değerine göre yeniden ayarlayın.

### K-107: Faz sırası hatalı veya faz eksik

**Önem derecesi:** Kritik

**Belirtiler:** Kompresör ana ekranda faz hatası uyarısı verir ve devreye girmez. Motor kalkış yapmaz veya kontaktörler çekmez.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Besleme hattında faz kaybı | En olası (yaklaşık %70) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Pano girişinde gevşek bağlantı | Olası (yaklaşık %30) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve kilitleme-etiketleme uygulayın.
2. Besleme hattında faz kaybı olup olmadığını ölçü aletiyle kontrol edin.
3. Pano girişindeki bağlantıları kontrol edin ve gevşek terminalleri sıkın.
4. Eksik faz veya sıra sorunu giderildikten sonra enerjiyi verip kompresörü test edin.

### K-108: Emiş valfi kapanmıyor (yüksüz çalışmaya geçmiyor)

**Önem derecesi:** Orta

**Belirtiler:** Kompresör yükten düşmez ve sürekli yüksek basınç üretmeye devam eder. Basınç limit aşımlarına ulaşabilir veya emniyet valfi açabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Selenoid valf bobini arızalı | En olası (yaklaşık %45) | KP-1016 (Selenoid valf 24 V) |
| Emiş valfi pistonu sıkışmış | Olası (yaklaşık %35) | KP-1004 (Emiş valfi tamir takımı) |
| Kontrol hattında tıkanıklık | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve sistem basıncını tamamen boşaltın.
2. KP-1016 Selenoid valf 24 V bobinini ve enerji beslemesini kontrol edin, arızalıysa değiştirin.
3. Kontrol hattındaki olası tıkanıklıkları kontrol edin ve temizleyin.
4. KP-1004 Emiş valfi tamir takımı kullanarak emniyetli şekilde emniş valfi pistonunu kontrol edip bakımını yapın.

### K-109: Kayış kopması veya kayma algılandı

**Önem derecesi:** Yüksek

**Belirtiler:** Çalışma sırasında kayış bölgesinden anormal sürtünme veya çığlık sesleri duyulur. Kompresör devir düşüklüğü veya kayma hatası vererek durur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Tahrik kayışı aşınmış | En olası (yaklaşık %60) | KP-1010 (Tahrik kayışı seti) |
| Kayış gerdirme mekanizması arızası | En olası (yaklaşık %40) | KP-1011 (Kayış gerdirme mekanizması) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve kilitleme-etiketleme yapın.
2. KP-1010 Tahrik kayışı setini inceleyin, aşınma veya kopma varsa yenisiyle değiştirin.
3. KP-1011 Kayış gerdirme mekanizmasını kontrol edin, mekanik bir arıza varsa onarın veya değiştirin.
4. Kayış gerginliğini üretici değerine göre ayarlayıp test edin.

### K-110: Vida bloğunda anormal ses ve titreşim

**Önem derecesi:** Kritik

**Belirtiler:** Kompresör gövdesinde şiddetli sarsıntı ve gürültülü çalışma gözlenir. Cihaz yüksek titreşim nedeniyle alarm verip durabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Vida bloğu rulmanları aşınmış | En olası (yaklaşık %55) | KP-1012 (Vida bloğu rulman seti) |
| Titreşim takozları yıpranmış | Olası (yaklaşık %30) | KP-1025 (Titreşim takozu seti) |
| Vida bloğu hasarlı, değişim gerekli | Daha az olası (yaklaşık %15) | KP-1013 (Vida bloğu (revizyonlu)) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve basıncı boşaltın.
2. KP-1025 Titreşim takozu setini kontrol edin, yıpranan takozları yenileyin.
3. KP-1012 Vida bloğu rulman setini kontrol edin, aşınma varsa değiştirin.
4. Vida bloğunda yapısal hasar varsa KP-1013 Vida bloğu (revizyonlu) ile değişim sağlayın.

### K-111: Basınç sensörü sinyal hatası

**Önem derecesi:** Orta

**Belirtiler:** Ekran basınç değerini yanlış gösterir veya basınç hatası bildirerek kompresör çalışmayı reddeder. Basınç okuması sıfır veya sabit kalır.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Basınç transmitteri arızalı | En olası (yaklaşık %60) | GN-9005 (Basınç transmitteri 0-400 bar) |
| Sensör kablosu hasarlı | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve basınç hattındaki basıncı tamamen boşaltın.
2. Sensör kablosunda fiziksel hasar, kopukluk veya ezilme olup olmadığını kontrol edin.
3. GN-9005 Basınç transmitteri 0-400 bar bağlantılarını ve terminallerini kontrol edin.
4. Arıza devam ederse basınç transmitterini yenisiyle değiştirin.

### K-112: Sıcaklık sensörü sinyal hatası

**Önem derecesi:** Orta

**Belirtiler:** Kontrol panelinde sıcaklık değeri okunamaz veya sensör arıza kodu görünür. Kompresör sıcaklık verisini alamadığı için çalışmaz.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| PT100 sensörü arızalı | En olası (yaklaşık %65) | GN-9006 (Sıcaklık sensörü PT100) |
| Sensör soketi oksitlenmiş | Olası (yaklaşık %35) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Kompresörün enerjisini kesin ve soğumasını bekleyin.
2. Sensör soketini sökerek oksitlenme veya korozyon olup olmadığını kontrol edin, gerekirse temizleyin.
3. GN-9006 Sıcaklık sensörü PT100 kablo bağlantılarını ve bütünlüğünü kontrol edin.
4. Sensör arızalı ise yenisiyle değiştirin ve test edin.

### K-113: Kondens tahliye edilmiyor

**Önem derecesi:** Düşük

**Belirtiler:** Kondens tahliye edilmiyor hatası alındığında hava tankında ve filtrelerde su biriktiği gözlemlenir. Otomatik tahliye sisteminden su atılmadığı fark edilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Otomatik tahliye valfi tıkalı | En olası (yaklaşık %70) | KP-1017 (Otomatik kondens tahliye valfi) |
| Tahliye zamanlayıcı ayarı hatalı | Olası (yaklaşık %30) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme (LOTO) uygulayın.
2. Sistemdeki basınçlı havası tamamen boşaltın.
3. KP-1017 Otomatik kondens tahliye valfi sökerek tıkanıklık olup olmadığını kontrol edin, gerekirse temizleyin.
4. Tahliye zamanlayıcı ayarlarını üretici değerine göre kontrol edin ve düzeltin.
5. Valf elektrik bağlantılarını ve enerji beslemesini kontrol edin.

### K-114: Emniyet valfi açıyor

**Önem derecesi:** Yüksek

**Belirtiler:** Emniyet valfi açıyor hatası ile birlikte kompresör ani basınç tahliyesi yapar ve güvenlik amacıyla durur. Sistem basıncının normal çalışma sınırlarını aştığı görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Basınç anahtarı ayarı yüksek | En olası (yaklaşık %40) | KP-1022 (Basınç anahtarı) |
| Minimum basınç valfi sıkışmış | Olası (yaklaşık %35) | KP-1006 (Minimum basınç valfi) |
| Emniyet valfi yayı yorulmuş | Olası (yaklaşık %25) | KP-1018 (Emniyet valfi 13 bar) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme (LOTO) uygulayın.
2. Sistem basıncını tamamen boşaltın.
3. KP-1022 Basınç anahtarı ayarlarını üretici değerine göre kontrol edin.
4. KP-1006 Minimum basınç valfi sökerek sıkışma olup olmadığını kontrol edin ve temizleyin.
5. KP-1018 Emniyet valfi 13 bar elemanının yay yorgunluğunu ve sızdırmazlığını kontrol edin, gerekirse değiştirin.

### K-115: Kontrol ünitesi haberleşme hatası

**Önem derecesi:** Orta

**Belirtiler:** Kontrol ünitesi haberleşme hatası durumunda ekran kararır veya veri aktarımı kesilir. Kompresör kumanda panelinden komut almaz.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kontrol ünitesi ana kartı arızalı | En olası (yaklaşık %40) | KP-1019 (Kontrol ünitesi ana kartı) |
| 24 V güç kaynağı gerilimi düşük | Olası (yaklaşık %35) | GN-9011 (24 V DC güç kaynağı 10 A) |
| Yazılım güncellemesi gerekiyor | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme (LOTO) uygulayın.
2. GN-9011 24 V DC güç kaynağı 10 A çıkış gerilimini ölçün, düşükse ayarlayın.
3. KP-1019 Kontrol ünitesi ana kartı bağlantı kablolarını ve soketlerini kontrol edin.
4. Kontrol ünitesi yazılım sürümünü kontrol edin, gerekirse üretici talimatına göre güncelleme yapın.
5. Enerji vererek sistemin haberleşmesini test edin.

### K-116: Periyodik bakım zamanı geldi

**Önem derecesi:** Düşük

**Belirtiler:** Periyodik bakım zamanı geldi uyarısı kontrol paneli ekranında belirir. Kompresör çalışmaya devam edebilir ancak bakım uyarısı süre aşımını bildirir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Çalışma saati bakım eşiğini geçti | En olası (yaklaşık %100) | KP-1001 (Hava emiş filtresi), KP-1002 (Yağ filtresi), KP-1003 (Yağ separatör elemanı) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme (LOTO) uygulayın.
2. Basınçlı havayı tamamen boşaltın.
3. KP-1001 Hava emiş filtresi elemanını yenisiyle değiştirin.
4. KP-1002 Yağ filtresi elemanını yenisiyle değiştirin.
5. KP-1003 Yağ separatör elemanı değişimini yapın.
6. Bakım sayacını kontrol paneli üzerinden sıfırlayın.
