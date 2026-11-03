---
title: Hidrolik Pres 300 Ton Servis Kılavuzu
doc_type: manual
model: X-300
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

# Hidrolik Pres 300 Ton (X-300) Servis Kılavuzu

## 1. Genel Bilgiler

Hidrolik Pres 300 Ton (X-300), metal şekillendirme, presleme ve montaj işlemlerini gerçekleştirmek üzere tasarlanmış endüstriyel bir hidrolik presdir. Makinanın güvenli ve verimli çalışmasını sağlayan ana bileşenleri şunlardır:

* **Hidrolik pompa:** Sisteme basınçlı hidrolik yağ sağlar.
* **Ana silindir:** Presleme için gerekli yüksek kuvveti üretir.
* **Basınç valfleri:** Sistem basıncını düzenler ve sınırlar.
* **Yön kontrol valfi:** Hidrolik akışın yönünü değiştirerek silindir hareketini kontrol eder.
* **Yağ soğutucu:** Hidrolik yağın çalışma sıcaklığını ideal aralıkta tutar.
* **Işık perdesi:** Operatör güvenliğini sağlamak için tehlikeli alanı denetler.
* **Kontrol kartı:** Presin elektronik ve mantıksal operasyonlarını yönetir.

Makinanın garanti süresi 24 aydır.

## 2. Emniyet Kuralları

Servis, bakım veya onarım işlemlerine başlamadan önce aşağıdaki zorunlu adımları mutlaka uygulayın:

* Ana elektrik enerjisini ana şalterden kesin ve kilitleyin (LOTO - Kilitleme/Etiketleme).
* Hidrolik sistemdeki basıncı tamamen boşaltın ve basınç göstergesinden (HP-3023) sıfır basınç okunduğunu doğrulayın.
* Hareketli mekanik aksamların düşmesini veya hareket etmesini engellemek için mekanik emniyet takozları kullanın.
* Sıcak yüzeylerde (hidrolik yağ ve ana motor HP-3020) yanık riskine karşı soğuma süresi bekleyin.
* Çalışma alanında kişisel koruyucu ekipman (iş ayakkabısı, iş gözlüğü, eldiven) kullanın.

## 3. Periyodik Bakım

Bakım çalışmalarında sadece belirtilen parça numaralarına sahip malzemeleri kullanın.

| Periyot | Kontrol / İşlem | Parça Numarası (Gerektiğinde) |
| :--- | :--- | :--- |
| Günlük | Işık perdesinin (HP-3016) ve acil stop butonunun (GN-9007) işlevselliğini test edin. | - |
| Günlük | Hidrolik yağ seviyesini tank üzerindeki yağ seviye şamandırasından (HP-3019) kontrol edin. | - |
| Haftalık | Hidrolik hortum takımlarını (HP-3014) sızıntı ve aşınma açısından gözle kontrol edin. | - |
| Haftalık | Pano soğutma fanının (GN-9014) hava akışını ve filtrelerini kontrol edin. | - |
| Aylık | Hidrolik dönüş filtresi elemanını (GN-9015) değiştirin. | GN-9015 |
| Aylık | Tabla yağlama pompasının (HP-3022) yağ seviyesini kontrol edin ve eksikse endüstriyel gres (GN-9003) ile takviye edin. | GN-9003, HP-3022 |
| Yıllık | Hidrolik yağı tamamen boşaltın ve yenisiyle değiştirin. | GN-9002 |
| Yıllık | Pompa kaplini ve lastiğini (HP-3003) aşınma yönünden kontrol edin, gerekirse değiştirin. | HP-3003 |

## 4. Hata Kodları ve Arıza Giderme

Olasılık değerleri Anadolu Makina saha servis kayıtlarına dayanır. Kontrol adımlarına en olası nedenden başlayın.

### E-201: Hidrolik yağ sıcaklığı yüksek

**Önem derecesi:** Yüksek

**Belirtiler:** Pres çalışırken hidrolik yağ sıcaklığı hızla yükselir ve kontrol panelinde uyarı lambası yanar. Operatör, yağ tankı çevresinde aşırı ısınma hissedebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Yağ soğutucu eşanjör kirli | En olası (yaklaşık %40) | HP-3012 (Yağ soğutucu eşanjör) |
| Yağ seviyesi düşük | Olası (yaklaşık %30) | GN-9002 (Hidrolik yağ HLP 46, 20 L) |
| Basınç emniyet valfi sürekli açıkta (bypass) | Olası (yaklaşık %30) | HP-3006 (Basınç emniyet valfi) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. HP-3012 Yağ soğutucu eşanjörü kontrol edin ve temizleyin.
3. GN-9002 Hidrolik yağ HLP 46, 20 L seviyesini kontrol edin, gerekirse ekleyin.
4. HP-3006 Basınç emniyet valfini kontrol edin, sürekli açıkta (bypass) kalıp kalmadığını inceleyin.

### E-202: Yağ seviyesi düşük

**Önem derecesi:** Orta

**Belirtiler:** Hidrolik yağ seviyesi kritik sınırın altına düşer ve sistem basınç hatası verebilir. Çevrede veya bağlantı noktalarında yağ birikintileri gözlemlenebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Hortum bağlantısında kaçak | En olası (yaklaşık %45) | HP-3014 (Hidrolik hortum takımı (yüksek basınç)) |
| Silindir keçesinden kaçak | Olası (yaklaşık %35) | HP-3004 (Ana silindir keçe takımı) |
| Seviye şamandırası arızalı | Daha az olası (yaklaşık %20) | HP-3019 (Yağ seviye şamandırası) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, basıncı boşaltın ve kilitleme-etiketleme yapın.
2. HP-3014 Hidrolik hortum takımı (yüksek basınç) bağlantılarını ve contalarını kontrol edin.
3. HP-3004 Ana silindir keçe takımını inceleyerek sızıntı olup olmadığını gözlemleyin.
4. HP-3019 Yağ seviye şamandırasını kontrol edin ve elektriksel bağlantılarını test edin.

### E-203: Hidrolik filtre tıkalı

**Önem derecesi:** Düşük

**Belirtiler:** Sistem akışında yavaşlama ve hidrolik devrede basınç dalgalanmaları görülür. Filtre üzerindeki kirlilik göstergesi uyarı verebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Dönüş filtresi elemanı ömrünü doldurmuş | En olası (yaklaşık %80) | GN-9015 (Hidrolik dönüş filtresi elemanı) |
| Yağ kirlenmiş, yağ değişimi gerekli | Daha az olası (yaklaşık %20) | GN-9002 (Hidrolik yağ HLP 46, 20 L), GN-9015 (Hidrolik dönüş filtresi elemanı) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. GN-9015 Hidrolik dönüş filtresi elemanını sökün ve kontrol edin.
3. Filtre tıkalıysa GN-9015 Hidrolik dönüş filtresi elemanını yenisiyle değiştirin.
4. Yağ kirliliği durumunda GN-9002 Hidrolik yağ HLP 46, 20 L değişimini yapın.

### E-204: Hidrolik basınç düşük

**Önem derecesi:** Yüksek

**Belirtiler:** Pres presleme esnasında yeterli kuvveti uygulayamaz ve manometrede istenen basınç değerine ulaşılamaz. İşlem yarım kalabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Hidrolik pompa contası aşınmış | En olası (yaklaşık %50) | HP-3001 (Hidrolik pompa conta seti) |
| Hidrolik yağ seviyesi düşük | Olası (yaklaşık %30) | GN-9002 (Hidrolik yağ HLP 46, 20 L) |
| Basınç emniyet valfi arızası | Daha az olası (yaklaşık %20) | HP-3006 (Basınç emniyet valfi) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, basıncı boşaltın ve kilitleme-etiketleme uygulayın.
2. GN-9002 Hidrolik yağ HLP 46, 20 L seviyesini kontrol edin.
3. HP-3001 Hidrolik pompa conta setini inceleyerek aşınma veya kaçak kontrolü yapın.
4. HP-3006 Basınç emniyet valfini kontrol edin ve ayarlarını üretici değerine göre gözden geçirin.

### E-205: Pres strok sonunda basınç tutmuyor

**Önem derecesi:** Yüksek

**Belirtiler:** Pres strok sonuna ulaştığında pozisyonu ve basıncı sabitleyemez, basınç yavaşça düşer. İş parçasında istenen form kalitesi elde edilemez.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Ana silindir keçeleri aşınmış | En olası (yaklaşık %50) | HP-3004 (Ana silindir keçe takımı) |
| Pilot çek valf kaçırıyor | Olası (yaklaşık %30) | HP-3010 (Pilot çek valf) |
| Yön kontrol valfinde iç kaçak | Daha az olası (yaklaşık %20) | HP-3008 (Yön kontrol valfi 4/3) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, basıncı boşaltın ve kilitleme-etiketleme uygulayın.
2. HP-3004 Ana silindir keçe takımını kontrol edin, aşınma varsa değiştirin.
3. HP-3010 Pilot çek valfi sökerek kaçak yapıp yapmadığını kontrol edin.
4. HP-3008 Yön kontrol valfi 4/3 ün iç kaçak durumunu test edin.

### E-206: Pompa gürültülü çalışıyor (kavitasyon)

**Önem derecesi:** Orta

**Belirtiler:** Pompa çalışırken aşırı gürültülü ve sarsıntılı ses çıkarır. Hidrolik sistemde kavitasyona bağlı titreşimler hissedilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Emiş süzgeci tıkalı | En olası (yaklaşık %45) | HP-3013 (Emiş süzgeci) |
| Yağ seviyesi düşük | Olası (yaklaşık %30) | GN-9002 (Hidrolik yağ HLP 46, 20 L) |
| Pompa kaplini lastiği yıpranmış | Olası (yaklaşık %25) | HP-3003 (Pompa kaplini ve lastiği) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. GN-9002 Hidrolik yağ HLP 46, 20 L seviyesini kontrol edin.
3. HP-3013 Emiş süzgecini sökün ve tıkanıklık olup olmadığını kontrol ederek temizleyin.
4. HP-3003 Pompa kaplini ve lastiğini inceleyin, yıpranma varsa değiştirin.

### E-207: Koç yavaş iniyor

**Önem derecesi:** Orta

**Belirtiler:** Presin koçu aşağı yönlü hareketinde normalden belirgin şekilde daha yavaş inmektedir. Bu durum döngü sürelerinin uzamasına ve verim kaybına yol açar.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Oransal basınç valfi ayarı bozuk | En olası (yaklaşık %40) | HP-3007 (Oransal basınç valfi) |
| Yön valfi bobini zayıf | Olası (yaklaşık %35) | HP-3009 (Valf bobini 24 V DC) |
| Yağ viskozitesi uygun değil (soğuk yağ) | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, hidrolik basıncı boşaltın ve kilitleme-etiketleme prosedürünü uygulayın.
2. Yağ sıcaklığını kontrol edin; yağ çok soğuk ise viskozite uygun olmayabilir, sistemi ısıtın.
3. HP-3009 Valf bobini 24 V DC bileşenini kontrol ederek zayıf olup olmadığını inceleyin.
4. HP-3007 Oransal basınç valfi ayarlarını üretici değerine göre kontrol edin ve gerekirse yeniden ayarlayın.

### E-208: Koç üst noktada durmuyor

**Önem derecesi:** Yüksek

**Belirtiler:** Pres koçu yukarı kalktığında üst noktada durması gerektiği yerde durmamakta veya bu noktayı aşmaktadır. Operatör döngü sonu konumunda duruş hatası gözlemler.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Üst nokta yaklaşım sensörü arızalı | En olası (yaklaşık %55) | GN-9004 (Endüktif yaklaşım sensörü M12) |
| Doğrusal cetvel kalibrasyonu bozuk | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Doğrusal cetvel arızalı | Daha az olası (yaklaşık %20) | HP-3015 (Doğrusal cetvel (pozisyon sensörü)) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, hidrolik basıncı boşaltın ve kilitleme-etiketleme prosedürünü uygulayın.
2. GN-9004 Endüktif yaklaşım sensörü M12 bileşenini fiziksel olarak kontrol edin, arızalı ise değiştirin.
3. HP-3015 Doğrusal cetvel (pozisyon sensörü) kalibrasyonunu kontrol edin.
4. Doğrusal cetvel kalibrasyonu bozuk ise üretici değerine göre yeniden kalibre edin.
5. HP-3015 Doğrusal cetvel (pozisyon sensörü) arızalı ise yenisiyle değiştirin.

### E-209: Işık perdesi ihlali

**Önem derecesi:** Kritik

**Belirtiler:** Pres çalışma esnasında ani olarak durur ve ışık perdesi ihlali uyarısı verir. Herhangi bir fiziksel engelleme yokken de bu hata tekrarlanabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Işık perdesi lensleri kirli veya hizasız | En olası (yaklaşık %50) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Işık perdesi verici-alıcı arızası | Olası (yaklaşık %30) | HP-3016 (Işık perdesi (verici-alıcı seti)) |
| Güvenlik rölesi arızalı | Daha az olası (yaklaşık %20) | GN-9008 (Güvenlik rölesi) |

**Kontrol ve giderme adımları**

1. Işık perdesi lenslerinin temizliğini ve hizasını kontrol edin, kirliyse temizleyin.
2. HP-3016 Işık perdesi (verici-alıcı seti) bileşenini test ederek verici veya alıcı arızasını kontrol edin.
3. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayarak GN-9008 Güvenlik rölesi bileşenini kontrol edin.
4. Arızalı olduğu tespit edilen GN-9008 Güvenlik rölesi parçasını yenisiyle değiştirin.

### E-210: İki el kumanda senkron hatası

**Önem derecesi:** Yüksek

**Belirtiler:** Pres çift el kumanda butonları ile başlatılmak istendiğinde devreye girmez ve senkronizasyon hatası bildirir. Butonlara aynı anda basılmasına rağmen makine kalkış yapmaz.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Butonlardan biri arızalı | En olası (yaklaşık %60) | HP-3021 (İki el kumanda ünitesi) |
| Operatör kullanım hatası | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Operatör kullanım hatası olup olmadığını anlamak için butonlara aynı anda ve doğru sürede basıldığını gözlemleyin.
2. HP-3021 İki el kumanda ünitesi butonlarını ve bağlantılarını kontrol edin.
3. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayarak HP-3021 İki el kumanda ünitesi bileşenini test edin.
4. Arızalı buton veya ünite bileşenini üretici talimatlarına göre değiştirin.

### E-211: Valf bobini açık devre

**Önem derecesi:** Orta

**Belirtiler:** Sistem ilgili valfi sürmeye çalıştığında açık devre hatası bildirir ve ilgili hidrolik fonksiyon gerçekleşmez. Elektriksel arıza uyarısı ekranda görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Valf bobini yanmış | En olası (yaklaşık %70) | HP-3009 (Valf bobini 24 V DC) |
| Bobin konnektörü gevşek | Olası (yaklaşık %30) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. HP-3009 Valf bobini 24 V DC konnektörünün gevşek olup olmadığını kontrol edin, gevşekse sıkın.
3. HP-3009 Valf bobini 24 V DC direncini ölçerek bobinin yanık olup olmadığını kontrol edin.
4. Bobin yanmış ise HP-3009 Valf bobini 24 V DC parçasını yenisiyle değiştirin.

### E-212: Pozisyon sensörü sinyali yok

**Önem derecesi:** Yüksek

**Belirtiler:** Pres ekranında pozisyon bilgisi alınamaz ve hareket kontrolü durur. Kontrol ünitesi koçun konumunu okuyamadığı için eksen hatası verir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Doğrusal cetvel arızalı | En olası (yaklaşık %50) | HP-3015 (Doğrusal cetvel (pozisyon sensörü)) |
| Sensör kablosu ezilmiş | En olası (yaklaşık %50) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. Sensör kablosunda ezilme, kopma veya hasar olup olmadığını gözle ve fiziksel olarak kontrol edin.
3. HP-3015 Doğrusal cetvel (pozisyon sensörü) bağlantılarını ve enerji beslemesini kontrol edin.
4. Sensör kablosu ezilmiş veya HP-3015 Doğrusal cetvel (pozisyon sensörü) arızalı ise ilgili parçaları değiştirin.

### E-213: Akümülatör ön dolum basıncı düşük

**Önem derecesi:** Orta

**Belirtiler:** Presin hidrolik sisteminde basınç tutma sorunları gözlenir ve akümülatör performansı düşer. Operatör döngü sırasında basınç dalgalanmaları fark edebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Akümülatör membranı yırtık | En olası (yaklaşık %60) | HP-3011 (Hidrolik akümülatör membranı) |
| Azot ön dolumu yetersiz | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Çalışmaya başlamadan önce ana enerjiyi kesin ve hidrolik sistemi güvenli bir şekilde basınçtan arındırın.
2. Azot ön dolum basıncını kontrol edin, yetersizse üretici değerine göre gaz basıncını tamamlayın.
3. HP-3011 Hidrolik akümülatör membranını kontrol edin, yırtık varsa değiştirin.
4. Basınç testini gerçekleştirerek sistemin kararlılığını doğrulayın.

### E-214: Tabla yağlama hatası

**Önem derecesi:** Düşük

**Belirtiler:** Tabla hareketlerinde sürtünme artışı ve sesler duyulabilir. Tabla yağlama sisteminde yetersiz yağlama belirtileri görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Tabla yağlama pompası arızalı | En olası (yaklaşık %60) | HP-3022 (Tabla yağlama pompası) |
| Yağlama hattı tıkalı | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. Yağlama hattını kontrol edin, tıkanıklık varsa temizleyin.
3. HP-3022 Tabla yağlama pompasını kontrol edin, arızalıysa onarın veya değiştirin.
4. Yağlama döngüsünü manuel olarak tetikleyerek akışı doğrulayın.

### E-215: Ana motor termik attı

**Önem derecesi:** Yüksek

**Belirtiler:** Ana motor ani olarak durur ve kontrol panosunda termik hata uyarısı belirir. Pres çalışmasını durdurur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Termik röle arızalı | Olası (yaklaşık %35) | GN-9010 (Termik röle 25-32 A) |
| Pompa zorlanıyor (yüksek basınçta uzun çalışma) | Olası (yaklaşık %35) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Ana motor sargı izolasyonu zayıf | Olası (yaklaşık %30) | HP-3020 (Ana motor 30 kW) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve elektrik panosunda kilitleme-etiketleme yapın.
2. Pompanın zorlanmasına neden olabilecek yüksek basınçta uzun çalışma durumunu kontrol edin.
3. GN-9010 Termik röle 25-32 A bileşenini ve ayarlarını kontrol edin, arızalıysa değiştirin.
4. HP-3020 Ana motor 30 kW sargı izolasyonunu ölçün, zayıfsa bakım yapın veya değiştirin.

### E-216: Kızak boşluğu fazla

**Önem derecesi:** Orta

**Belirtiler:** Pres çalışması sırasında tablada yanal oynamalar ve titreşimler gözlenir. Parça kalitesinde sapmalar yaşanabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kızak aşınma plakaları aşınmış | En olası (yaklaşık %80) | HP-3017 (Kızak aşınma plakası seti) |
| Kızak ayar civataları gevşek | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Pres hareketli aksamını güvenli konuma alın ve enerjiyi kesin.
2. Kızak ayar civatalarını kontrol edin, gevşekse üretici değerine göre sıkın.
3. HP-3017 Kızak aşınma plakası seti durumunu kontrol edin, aşınma varsa değiştirin.
4. Ayar ve değişim sonrası boşlukları kontrol ederek testi tamamlayın.

### E-217: Kontrol kartı haberleşme hatası

**Önem derecesi:** Orta

**Belirtiler:** Kontrol paneli ile pres arasında veri akışı kesilir ve sistem hata mesajı verir. Pres komutlara tepki vermez.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kontrol kartı arızalı | En olası (yaklaşık %40) | HP-3024 (Kontrol kartı (pres)) |
| 24 V güç kaynağı arızalı | Olası (yaklaşık %35) | GN-9011 (24 V DC güç kaynağı 10 A) |
| PLC giriş kartı arızalı | Olası (yaklaşık %25) | GN-9012 (PLC dijital giriş kartı 16 kanal) |

**Kontrol ve giderme adımları**

1. Elektrik panosunun ana enerjisini kesin ve güvenlik önlemlerini alın.
2. GN-9011 24 V DC güç kaynağı 10 A çıkış voltajını ölçün, arızalıysa değiştirin.
3. GN-9012 PLC dijital giriş kartı 16 kanal durumunu kontrol edin, arızalıysa değiştirin.
4. HP-3024 Kontrol kartı (pres) bağlantılarını ve kartın kendisini kontrol edin, arızalıysa değiştirin.

### E-218: Basınç transmitteri sinyal hatası

**Önem derecesi:** Orta

**Belirtiler:** Ekran üzerindeki basınç değeri sıfır kalır veya dalgalı ve hatalı gösterilir. Pres basınç kontrolünü sağlayamaz.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Basınç transmitteri arızalı | En olası (yaklaşık %65) | GN-9005 (Basınç transmitteri 0-400 bar) |
| Transmitter kablosu hasarlı | Olası (yaklaşık %35) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve basınç hattının basıncını boşaltın.
2. Transmitter kablosunu gözle ve fiziksel olarak kontrol edin, hasar varsa onarın veya yenileyin.
3. GN-9005 Basınç transmitteri 0-400 bar bağlantılarını ve sinyal çıkışını kontrol edin, arızalıysa değiştirin.
4. Sisteme enerji verip basınç okumasını kalibre edin ve test edin.
