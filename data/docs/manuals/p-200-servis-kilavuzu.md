---
title: Yatay Akışlı Paketleme Makinası Servis Kılavuzu
doc_type: manual
model: P-200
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

# Yatay Akışlı Paketleme Makinası (P-200) Servis Kılavuzu

## 1. Genel Bilgiler (makinanın amacı ve ana bileşenlerin kısa açıklaması)
P-200 Yatay Akışlı Paketleme Makinası, gıda ve gıda dışı ürünlerin yatay eksende ambalaj filmi ile sarılarak paketlenmesi amacıyla tasarlanmıştır. Makinanın garanti süresi 18 aydır.

Ana bileşenler ve kısa açıklamaları:
- **Kaynak çeneleri:** Ambalaj filminin boyuna ve enine sızdırmazlık kaynak dikişini yapar.
- **Termo kafa:** Kaynak işlemi için gerekli ısı enerjisini sağlar.
- **Film çekme ünitesi:** Ambalaj bobininden filmi kontrollü şekilde makineye çeker.
- **Kesme bıçağı:** Kaynaktan çıkan paketleri birbirinden ayırır.
- **Fotosel:** Baskılı filmlerdeki renk işaretlerini okuyarak kesim ve paket boyu hizalamasını yapar.
- **Konveyör:** Paketlenecek ürünleri kaynak bölgesine taşır.
- **Servo sistem:** Çene hareketlerini ve film beslemesini yüksek hassasiyetle senkronize eder.

## 2. Emniyet Kuralları (madde madde, servis öncesi zorunlu adımlar dahil)
- Servis, bakım ve onarım çalışmalarına başlamadan önce makinanın ana enerji beslemesini kesin ve kilitleyin (LOTO uygulayın).
- Pnömatik sistem basıncını boşaltın ve pnömatik şartlandırıcıyı kapatın.
- Kaynak çeneleri ve termo kafa yüksek sıcaklığa ulaşır; müdahale öncesi parçaların tamamen soğumasını bekleyin.
- Koruma kapağı emniyet switch'i (PK-2022) devre dışıyken makineyi çalıştırmayın.
- Acil durumlarda acil stop butonunu (GN-9007) kullanın.
- Çalışma alanında yetkisiz kişilerin bulunmasına izin vermeyin.
- Orijinal yedek parça kullanın; üretici onaylı olmayan parçaları takmayın.

## 3. Periyodik Bakım (günlük, haftalık, aylık ve yıllık kontrol tablosu)

| Periyot | Kontrol / Bakım İşlemi | İlgili Parça / Malzeme |
| :--- | :--- | :--- |
| Günlük | Acil stop butonunu ve emniyet switch'lerini test edin. | GN-9007, PK-2022 |
| Günlük | Kaynak çenesi teflon bandını ve bıçağı kontrol edin, temizleyin. | PK-2004, PK-2006 |
| Günlük | Hava filtresi elemanı ve pnömatik şartlandırıcı su tahliyesini kontrol edin. | GN-9016, GN-9017 |
| Haftalık | Film çekme kayışı gerginliğini ve aşınmasını kontrol edin. | PK-2008 |
| Haftalık | Fotosel merceğini toz ve kirden arındırın. | PK-2011 |
| Haftalık | Konveyör bandı iz takibini ve gerginliğini kontrol edin. | PK-2012 |
| Aylık | Zincir ve dişli setini üretici değerine göre yağlayın. | GN-9003, PK-2023 |
| Aylık | Pano soğutma fanı filtrelerini temizleyin veya değiştirin. | GN-9014 |
| Aylık | Termokupl ve ısıtıcı rezistans bağlantılarını kontrol edin. | PK-2001, PK-2002 |
| Yıllık | Genel bakım kiti conta ve O-ringlerini yenileyin. | GN-9020 |
| Yıllık | Elektrik panosu klemens sıkılıklarını, kontaktör ve termik röleleri kontrol edin. | GN-9009, GN-9010 |

## 4. Hata Kodları ve Arıza Giderme

Olasılık değerleri Anadolu Makina saha servis kayıtlarına dayanır. Kontrol adımlarına en olası nedenden başlayın.

### P-201: Kaynak sıcaklığı set değerine ulaşmıyor

**Önem derecesi:** Yüksek

**Belirtiler:** Operatör kontrol panelinde kaynak sıcaklığının set değerine çıkmadığını görür. Paketleme işleminde yapışma kalitesi düşer.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Isıtıcı rezistans yanmış | En olası (yaklaşık %50) | PK-2001 (Termo kafa ısıtıcı rezistansı) |
| Termokupl arızalı | Olası (yaklaşık %30) | PK-2002 (Termokupl J tipi) |
| Sıcaklık kontrol cihazı arızalı | Daha az olası (yaklaşık %20) | PK-2003 (Sıcaklık kontrol cihazı) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve kilit altına alın (LOTO uygulayın).
2. PK-2001 Termo kafa ısıtıcı rezistansını kontrol edin ve yanık durumunda değiştirin.
3. PK-2002 Termokupl J tipi bağlantılarını ve çalışmasını kontrol edin, arızalıysa değiştirin.
4. PK-2003 Sıcaklık kontrol cihazının ayarlarını ve çıkışını kontrol edin, arızalıysa yenileyin.

### P-202: Kaynak sıcaklığı aşırı yüksek

**Önem derecesi:** Kritik

**Belirtiler:** Kaynak sıcaklığı hızla yükselerek aşırı sıcaklık uyarısı verir. Ambalaj filminde erime veya büzülme gözlemlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Sıcaklık kontrol cihazı arızalı | En olası (yaklaşık %50) | PK-2003 (Sıcaklık kontrol cihazı) |
| Termokupl yerinden çıkmış | En olası (yaklaşık %50) | PK-2002 (Termokupl J tipi) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve güvenliği sağlayın.
2. PK-2002 Termokupl J tipi sensörünün yerinden çıkıp çıkmadığını kontrol edin, yuvasına sabitleyin.
3. PK-2003 Sıcaklık kontrol cihazının röle çıkışını ve parametrelerini kontrol edin.
4. Arızalı olduğu tespit edilen PK-2003 Sıcaklık kontrol cihazını üretici değerine göre değiştirin.

### P-203: Paket kaynağı açılıyor

**Önem derecesi:** Orta

**Belirtiler:** Ürün ambalaj kaynak yerlerinden açılıyor veya sızdırma yapıyor. Paket bütünlüğü sağlanamıyor.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kaynak çenesi teflon bandı yıpranmış | En olası (yaklaşık %45) | PK-2004 (Kaynak çenesi teflon bandı) |
| Kaynak sıcaklığı düşük ayarlanmış | Olası (yaklaşık %30) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Kaynak çenesi hizası bozuk | Olası (yaklaşık %25) | PK-2005 (Kaynak çenesi komple) |

**Kontrol ve giderme adımları**

1. PK-2004 Kaynak çenesi teflon bandını kontrol edin, yıpranmışsa yenisiyle değiştirin.
2. Kaynak sıcaklığı düşük ayarlanmış olabilir; set değerini ambalaj malzemesine göre artırın.
3. PK-2005 Kaynak çenesi komple grubunun hizasını ve baskısını kontrol edin.
4. Hizası bozuk olan PK-2005 Kaynak çenesi komple bileşenini mekanik olarak ayarlayın.

### P-204: Film kopması

**Önem derecesi:** Orta

**Belirtiler:** Film ilerleme sırasında gerilerek ani şekilde kopuyor. Makine film hatası vererek duruyor.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Film bobin freni sıkı | En olası (yaklaşık %40) | PK-2010 (Film bobin fren balatası) |
| Film çekme kayışı aşınmış | Olası (yaklaşık %35) | PK-2008 (Film çekme kayışı) |
| Film kalitesi uygun değil | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. PK-2010 Film bobin fren balatasını kontrol edin, çok sıkı ise gerginliği gevşetin.
2. PK-2008 Film çekme kayışının aşınma durumunu kontrol edin, aşınmışsa değiştirin.
3. Kullanılan film kalitesinin makine şartlarına uygun olup olmadığını kontrol edin.
4. Gerekli mekanik kontrollerden sonra makineyi tekrar teste alın.

### P-205: Renk işareti okunamıyor

**Önem derecesi:** Orta

**Belirtiler:** Makine renk markasını kaçırıyor ve baskı hizalaması bozuluyor. Kesimler yanlış yerlerden yapılıyor.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Fotosel kirli veya ayarı bozuk | En olası (yaklaşık %55) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Fotosel arızalı | En olası (yaklaşık %45) | PK-2011 (Fotosel (renk işareti okuyucu)) |

**Kontrol ve giderme adımları**

1. Fotosel lensini temizleyin ve hassasiyet ayarını kontrol edin.
2. Fotosel ayarı bozuksa yeniden kalibrasyon yapın.
3. PK-2011 Fotosel (renk işareti okuyucu) kablo bağlantılarını kontrol edin.
4. Fotosel arızalı ise PK-2011 Fotosel (renk işareti okuyucu) parçasını değiştirin.

### P-206: Kesme hatası (paket ayrılmıyor)

**Önem derecesi:** Orta

**Belirtiler:** Paketler birbirinden tam olarak ayrılmıyor ve birbirine bağlı kalıyor. Kesme bölgesinde ezilme ve yırtılma görülüyor.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Bıçak körelmiş | En olası (yaklaşık %60) | PK-2006 (Bıçak (kesme)) |
| Bıçak tutucu gevşemiş | En olası (yaklaşık %40) | PK-2007 (Bıçak tutucu) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve güvenli çalışma alanı oluşturun.
2. PK-2006 Bıçak (kesme) keskinliğini kontrol edin, körelmişse değiştirin.
3. PK-2007 Bıçak tutucu mekanizmasının sıkılığını kontrol edin.
4. Gevşemiş olan PK-2007 Bıçak tutucu bağlantı cıvatalarını torklayarak sabitleyin.

### P-207: Film çekme motoru alarmı

**Önem derecesi:** Yüksek

**Belirtiler:** Makine film çekme işleminde durur ve ekranda motor alarmı uyarısı görülür. Film ilerlemez ve paketleme döngüsü başlarken hata kodu tetiklenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Film çekme motoru arızalı | En olası (yaklaşık %50) | PK-2009 (Film çekme motoru) |
| Frekans invertörü arızalı | Olası (yaklaşık %30) | GN-9018 (Frekans invertörü 7,5 kW) |
| Film yolu sıkışmış | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve kilitleme-etiketleme uygulayın.
2. Film yolunu kontrol edin, olası bir sıkışma varsa temizleyin.
3. GN-9018 Frekans invertörü 7,5 kW çıkışlarını ve hata loglarını kontrol edin.
4. PK-2009 Film çekme motoru bağlantılarını ve sargı direncini üretici değerine göre ölçün.
5. Gerekirse arızalı bileşeni üretici değerine göre değiştirin ve enerjiyi vererek test edin.

### P-208: Konveyör durdu

**Önem derecesi:** Orta

**Belirtiler:** Besleme konveyörü hareket etmez ve ürünler kaynak istasyonuna ilerlemez. Operatör panelinde konveyör durdu mesajı görüntülenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Konveyör tahrik motoru arızalı | En olası (yaklaşık %40) | PK-2013 (Konveyör tahrik motoru) |
| Zincir ve dişli aşınmış | Olası (yaklaşık %30) | PK-2023 (Zincir ve dişli seti) |
| Konveyör bandı kaymış | Olası (yaklaşık %30) | PK-2012 (Konveyör bandı) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve emniyet prosedürlerini uygulayın.
2. PK-2012 Konveyör bandı gerginliğini ve kayma durumunu kontrol edin.
3. PK-2023 Zincir ve dişli setini aşınma yönünden inceleyin, gerekirse yağlayın veya değiştirin.
4. PK-2013 Konveyör tahrik motoru elektrik bağlantılarını ve mekanik serbestliğini kontrol edin.
5. Enerji vererek sistemi test edin.

### P-209: Pnömatik basınç düşük

**Önem derecesi:** Orta

**Belirtiler:** Pnömatik pistonlar ve çeneler hareketsiz kalır, pnömatik basınç göstergesinde düşüş gözlenir. Makine basınç uyarısı vererek çalışmayı durdurur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Hava şartlandırıcısı filtresi tıkalı | En olası (yaklaşık %40) | GN-9017 (Pnömatik şartlandırıcı (filtre-regülatör)) |
| Pnömatik valf kaçırıyor | Olası (yaklaşık %35) | PK-2015 (Pnömatik valf 5/2) |
| Hat basıncı düşük | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Sistemdeki basınçlı hava hattını kapatın ve basıncı tamamen boşaltın.
2. Hat basıncını kontrol edin, regülatör giriş değerinin yeterli olduğundan emin olun.
3. GN-9017 Pnömatik şartlandırıcı (filtre-regülatör) haznesini ve filtresini kontrol edin, tıkalıysa temizleyin.
4. PK-2015 Pnömatik valf 5/2 bloklarında kaçak veya hava sızıntısı olup olmadığını dinleyin ve kontrol edin.
5. Basıncı tekrar verip sızdırmazlığı test edin.

### P-210: Vakum oluşmuyor

**Önem derecesi:** Düşük

**Belirtiler:** Film tutma veya transfer, vakum yetersizliği nedeniyle başarısız olur. Vakum sensörü algılama yapmadığı için işlem yarım kalır.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Vakum vantuzları yıpranmış | En olası (yaklaşık %50) | PK-2017 (Vakum vantuz seti) |
| Vakum jeneratörü tıkalı | En olası (yaklaşık %50) | PK-2016 (Vakum jeneratörü) |

**Kontrol ve giderme adımları**

1. Pnömatik ve vakum besleme hatlarının enerjisini kesin, basıncı boşaltın.
2. PK-2017 Vakum vantuz seti parçalarını aşınma, yırtılma veya deformasyon açısından kontrol edin, gerekirse değiştirin.
3. PK-2016 Vakum jeneratörü giriş ve çıkış hatlarını sökerek tıkanıklık kontrolü yapın.
4. Vakum regülasyonunu üretici değerine göre ayarlayın.
5. Enerji ve havayı vererek vakum testini gerçekleştirin.

### P-211: Kaynak çenesi servo alarmı

**Önem derecesi:** Yüksek

**Belirtiler:** Kaynak çeneleri hareket etmez veya ani duruş yapar. Sürücü ekranında servo alarm kodu belirir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Servo sürücü arızalı | En olası (yaklaşık %40) | PK-2019 (Servo sürücü) |
| Servo motor arızalı | Olası (yaklaşık %35) | PK-2018 (Servo motor (kaynak çenesi)) |
| Enkoder kablosu hasarlı | Olası (yaklaşık %25) | GN-9019 (Enkoder 1024 ppr) |

**Kontrol ve giderme adımları**

1. Makinenin ana enerjisini kesin ve kilitleme-etiketleme yapın.
2. GN-9019 Enkoder 1024 ppr kablosunu ve konnektörlerini fiziksel hasara karşı kontrol edin.
3. PK-2019 Servo sürücü üzerindeki hata kodunu okuyun.
4. PK-2018 Servo motor (kaynak çenesi) güç ve fren kablolarını kontrol edin.
5. Gerekli elektriksel ölçümleri yaptıktan sonra enerjiyi vererek sürücüyü resetleyin.

### P-212: Tartı sapması (gramaj hatası)

**Önem derecesi:** Orta

**Belirtiler:** Paket ağırlıkları hedeflenen gramajdan sapma gösterir veya ürünler sürekli tartı hatası verir. Ürün kalitesinde tutarsızlık gözlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Tartı hücresi kalibrasyonu bozuk | En olası (yaklaşık %60) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Tartı hücresi arızalı | En olası (yaklaşık %40) | PK-2020 (Tartı hücresi (load cell)) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesmeden önce mekanik temas ve sürtünme olup olmadığını gözlemleyin.
2. Tartı platformunun etrafında ürüne temas eden yabancı cisim olup olmadığını kontrol edin.
3. Tartı hücresi kalibrasyon prosedürünü üretici değerine göre yeniden uygulayın.
4. PK-2020 Tartı hücresi (load cell) mekanik bağlantılarını ve kablo bütünlüğünü kontrol edin.
5. Sorun devam ederse elektriksel ölçüm yapın ve arızalı bileşeni değiştirin.

### P-213: Etiket baskı kalitesi bozuk

**Önem derecesi:** Düşük

**Belirtiler:** Etiketler üzerindeki yazılar ve barkodlar silik, okunamaz veya eksik çıkmaktadır. Operatör etiket baskı kalitesinin bozulduğunu fark eder.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Etiket yazıcı kafası kirli | En olası (yaklaşık %60) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Etiket yazıcı kafası aşınmış | En olası (yaklaşık %40) | PK-2021 (Etiket yazıcı kafası) |

**Kontrol ve giderme adımları**

1. Öncelikle enerji beslemesini kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. Etiket yazıcı kafasını kontrol edin, kirli ise uygun temizleyici ile temizleyin.
3. Kafanın temizlenmesine rağmen sorun devam ediyorsa PK-2021 Etiket yazıcı kafası parçasını aşınma açısından inceleyin.
4. PK-2021 Etiket yazıcı kafası aşınmışsa yenisiyle değiştirin.

### P-214: Koruma kapağı açık

**Önem derecesi:** Orta

**Belirtiler:** Makine çalışmayı reddeder ve ekranda kapak açık uyarısı görünür. Operatör koruma kapağının kapalı olmasına rağmen makinenin devreye girmediğini gözlemler.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kapak emniyet switch'i arızalı | En olası (yaklaşık %50) | PK-2022 (Koruma kapağı emniyet switch'i) |
| Kapak tam kapanmıyor | En olası (yaklaşık %50) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve güvenliği sağlayın.
2. Kapağın tam kapanıp kapanmadığını ve mekanik bir engel olup olmadığını kontrol edin.
3. Kapak tam kapandığı halde hata devam ediyorsa PK-2022 Koruma kapağı emniyet switch'ini kontrol edin.
4. PK-2022 Koruma kapağı emniyet switch'i arızalı ise gerekli değişim veya onarımı yapın.

### P-215: Pnömatik silindir pozisyona gelmiyor

**Önem derecesi:** Orta

**Belirtiler:** İlgili hareketli mekanizma beklenen konuma ulaşmaz ve hareket yarıda kalır. Teknisyen pnömatik silindirin tam strok yapamadığını fark eder.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Pnömatik silindir keçesi kaçırıyor | En olası (yaklaşık %50) | PK-2014 (Pnömatik silindir Ø32) |
| Silindir sensörü arızalı | En olası (yaklaşık %50) | GN-9004 (Endüktif yaklaşım sensörü M12) |

**Kontrol ve giderme adımları**

1. Çalışmaya başlamadan önce ana enerji ve basınçlı hava hatlarını kesin, basıncı tamamen boşaltın ve kilitleme-etiketleme yapın.
2. PK-2014 Pnömatik silindir Ø32 ünitesini ve bağlantılarını hava kaçakları açısından kontrol edin.
3. Keçelerde kaçak şüphesi varsa PK-2014 Pnömatik silindir Ø32 iç yapısını inceleyin.
4. GN-9004 Endüktif yaklaşım sensörü M12 bileşeninin konumunu ve sinyal iletimini test edin.
5. Sensör arızalı ise GN-9004 Endüktif yaklaşım sensörü M12 parçasını değiştirin.

### P-216: Acil stop devrede

**Önem derecesi:** Düşük

**Belirtiler:** Makine hiçbir komuta yanıt vermez ve acil stop uyarısı verir. Operatör tüm emniyet devrelerinin normal olduğunu düşünmesine rağmen sistemi çalıştıramaz.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Acil stop butonu basılı bırakılmış | En olası (yaklaşık %60) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Acil stop butonu arızalı | En olası (yaklaşık %40) | GN-9007 (Acil stop butonu) |

**Kontrol ve giderme adımları**

1. Saha güvenliğini kontrol edin.
2. Acil stop butonunun basılı kalıp kalmadığını fiziksel olarak kontrol edin, basılı ise serbest bırakın.
3. Buton serbest bırakılmasına rağmen hata kalkmıyorsa GN-9007 Acil stop butonu elemanını kontrol edin.
4. GN-9007 Acil stop butonu arızalı ise elektrik bağlantılarını sökerek yenisiyle değiştirin.
