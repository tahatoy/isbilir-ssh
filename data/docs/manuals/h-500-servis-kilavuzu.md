---
title: Dikey CNC İşleme Merkezi Servis Kılavuzu
doc_type: manual
model: H-500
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

# Dikey CNC İşleme Merkezi (H-500) Servis Kılavuzu

## 1. Genel Bilgiler

H-500 Dikey CNC İşleme Merkezi, metal ve benzeri malzemelerin yüksek hassasiyetle frezeleme, delik delme ve kılavuz çekme işlemleri için tasarlanmış bir CNC Tezgahıdır. Garanti süresi 12 aydır. 

Makinenin ana bileşenleri şunlardır:
- **İş mili:** Kesici takımı yüksek devirde döndüren ve işleme operasyonunu gerçekleştiren ünitedir.
- **Eksen servo sistemi:** Tablanın ve kızakların X, Y, Z eksenlerinde hareketini sağlayan motor ve sürücü mekanizmasıdır.
- **Takım değiştirici:** Magazin ve iş mili arasında otomatik takviye ve takım değişimini gerçekleştiren sistemdir.
- **Merkezi yağlama:** Hareketli mekanik bileşenlerin sürtünmesini azaltmak için periyodik yağlama yapan sistemdir.
- **Soğutma sıvısı sistemi:** Kesme bölgesini soğutan ve talaş uzaklaştırmayı destekleyen sıvıyı sirküle eden sistemdir.
- **Talaş konveyörü:** Kesme sırasında oluşan talaşları tezgah dışına tahliye eden mekanizmadır.
- **CNC kontrol ünitesi:** Makinenin tüm eksen, iş mili ve yardımcı fonksiyonlarını yöneten ana kontrol sistemidir.

## 2. Emniyet Kuralları

- Servis, bakım ve onarım çalışmalarına başlamadan önce ana elektrik enerjisini kesin ve kilitlesin/etiketlesin (LOTO).
- Pnömatik ve hidrolik hatlardaki basıncı tamamen boşaltın.
- Çalışma alanında kişisel koruyucu donanım (iş gözlüğü, eldiven, çelik burunlu iş ayakkabısı) kullanın.
- Hareketli eksenler ve iş mili tamamen durmadan kapakları açmayın ve müdahale etmeyin.
- Elektrik panosuna yetkisiz kişilerin müdahale etmesine izin vermeyin.
- Bakım sonrası tüm emniyet ekipmanlarının ve kapı emniyet kilidinin (CN-5018) aktif olduğunu test edin.
- Acil stop butonunun (GN-9007) işlevselliğini her vardiya başında kontrol edin.

## 3. Periyodik Bakım

| Periyot | Kontrol / Bakım İşlemi | İlgili Parça / Malzeme |
| :--- | :--- | :--- |
| Günlük | Merkezi yağlama pompası seviyesini ve çalışma basıncını kontrol edin. | CN-5013 |
| Günlük | Soğutma sıvısı seviyesini kontrol edin, gerekirse ekleyin. | CN-5016 |
| Günlük | Hava körüğü setini ve eksen korumalarını hasara karşı kontrol edin. | CN-5021 |
| Haftalık | Soğutma sıvısı tankını temizleyin ve konsantre oranını ölçün. | CN-5016 |
| Haftalık | Talaş konveyörü motorunun çalışmasını ve tahliye kanalını kontrol edin. | CN-5017 |
| Haftalık | Kapı emniyet kilidinin mekanik ve elektriksel fonksiyonunu test edin. | CN-5018 |
| Aylık | Lineer kızak arabası ve bilyalı vida somunu yağlama dağıtım hatlarını kontrol edin. | CN-5011, CN-5010, CN-5014 |
| Aylık | Pano soğutma fanı filtrelerini temizleyin veya değiştirin. | GN-9014 |
| Aylık | Spindle soğutucu (chiller) fanını kontrol edin ve temizleyin. | CN-5020 |
| Yıllık | CNC kontrol ünitesi dahili bataryasını üretici değerine göre değiştirin. | CN-5019 |
| Yıllık | Genel bakım kiti (conta ve O-ring seti) ile hidrolik/pnömatik sızdırmazlık elemanlarını yenileyin. | GN-9020 |
| Yıllık | İş mili rulman setini ve pens tutucu setini hassasiyet ölçümüne göre kontrol edin/yenileyin. | CN-5001, CN-5005 |

## 4. Hata Kodları ve Arıza Giderme

Olasılık değerleri Anadolu Makina saha servis kayıtlarına dayanır. Kontrol adımlarına en olası nedenden başlayın.

### C-501: İş mili aşırı ısınma

**Önem derecesi:** Yüksek

**Belirtiler:** İş mili bölgesinde aşırı sıcaklık artışı gözlenir. Tezgah aşırı ısınma uyarısı vererek durur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| İş mili rulmanları aşınmış | En olası (yaklaşık %45) | CN-5001 (İş mili rulman seti) |
| Spindle soğutucu fanı arızalı | Olası (yaklaşık %35) | CN-5020 (Spindle soğutucu (chiller) fanı) |
| Yanlış kesme parametresi (aşırı yük) | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. CN-5020 Spindle soğutucu (chiller) fanının çalışıp çalışmadığını kontrol edin.
3. Yanlış kesme parametresi ve aşırı yük olup olmadığını operasyon şartlarına göre inceleyin.
4. CN-5001 İş mili rulman setinde aşınma veya ses kontrolü yapın.
5. Gerekli durumlarda üretici değerine göre parça değişimi sağlayın.

### C-502: İş mili sürücü alarmı

**Önem derecesi:** Yüksek

**Belirtiler:** İş mili dönmez ve ekranda sürücü alarmı kodu belirir. Eksen hareketleri durur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| İş mili sürücüsü arızalı | En olası (yaklaşık %40) | CN-5003 (İş mili sürücüsü) |
| İş mili motoru sargı arızası | Olası (yaklaşık %30) | CN-5002 (İş mili motoru) |
| Enkoder sinyali kayıp | Olası (yaklaşık %30) | GN-9019 (Enkoder 1024 ppr) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. GN-9019 Enkoder 1024 ppr kablo bağlantılarını ve sinyal kayıplarını kontrol edin.
3. CN-5002 İş mili motoru sargı dirençlerini ölçün.
4. CN-5003 İş mili sürücüsünün hata LED'lerini ve parametrelerini inceleyin.
5. Arızalı bileşeni üretici değerine göre değiştirin.

### C-503: Takım bağlanamıyor

**Önem derecesi:** Yüksek

**Belirtiler:** İş miline takım girmez veya takımı bırakmaz. Takım değiştirme döngüsü yarıda kalır.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Takım bağlama silindiri kaçırıyor | En olası (yaklaşık %45) | CN-5004 (Takım bağlama silindiri) |
| Pens tutucu (çekme pimi) aşınmış | Olası (yaklaşık %35) | CN-5005 (Pens tutucu (çekme pimi) seti) |
| Hava basıncı yetersiz | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Basınçlı hava hattını kapatın ve basıncı boşaltın.
2. Şebeke hava basıncının yeterli seviyede olup olmadığını manometreden kontrol edin.
3. CN-5004 Takım bağlama silindirinin kaçak yapıp yapmadığını inceleyin.
4. CN-5005 Pens tutucu (çekme pimi) setini sökerek aşınma durumunu kontrol edin.
5. Gerekli bakım ve parça değişimini tamamlayıp sistemi test edin.

### C-504: Takım değiştirme zaman aşımı

**Önem derecesi:** Orta

**Belirtiler:** Takım değiştirme esnasında mekanizma durur ve zaman aşımı hatası alınır. Kol veya magazin hareket etmez.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Takım magazini motoru arızalı | En olası (yaklaşık %40) | CN-5007 (Takım magazini motoru) |
| Takım değiştirici kolu hizasız | Olası (yaklaşık %30) | CN-5006 (Takım değiştirici kol) |
| Yaklaşım sensörü arızalı | Olası (yaklaşık %30) | GN-9004 (Endüktif yaklaşım sensörü M12) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi ve basınçlı havayı kesin, kilitleme-etiketleme uygulayın.
2. GN-9004 Endüktif yaklaşım sensörü M12'nin konumunu ve LED ışığını kontrol edin.
3. CN-5006 Takım değiştirici kolun hizasını mekanik olarak inceleyin.
4. CN-5007 Takım magazini motorunun mekanik sıkışma veya elektrik beslemesini kontrol edin.
5. Sorunlu parçayı üretici talimatlarına göre ayarlayın veya değiştirin.

### C-505: X ekseni servo alarmı

**Önem derecesi:** Yüksek

**Belirtiler:** X ekseni hareket etmez veya ani duruş yaparak servo alarmı verir. Tezgah acil duruma geçer.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Eksen servo sürücüsü arızalı | Olası (yaklaşık %35) | CN-5009 (Eksen servo sürücüsü) |
| Eksen servo motoru arızalı | Olası (yaklaşık %30) | CN-5008 (Eksen servo motoru) |
| Bilyalı vida zorlanıyor (yağlama eksik) | Olası (yaklaşık %35) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. Bilyalı vidanın yağlama eksikliği nedeniyle zorlanıp zorlanmadığını kontrol edin.
3. CN-5008 Eksen servo motoru güç ve fren kablolarını inceleyin.
4. CN-5009 Eksen servo sürücüsündeki hata kodunu okuyun.
5. Arızalı sürücü veya motoru üretici değerine göre yenisiyle değiştirin.

### C-506: Y ekseni servo alarmı

**Önem derecesi:** Yüksek

**Belirtiler:** Y ekseni hareket sırasında alarm verir ve eksen kilitlenir. Eksen konum hatası ekrana yansır.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Eksen servo sürücüsü arızalı | Olası (yaklaşık %35) | CN-5009 (Eksen servo sürücüsü) |
| Eksen servo motoru arızalı | Olası (yaklaşık %30) | CN-5008 (Eksen servo motoru) |
| Lineer kızak arabası hasarlı | Olası (yaklaşık %35) | CN-5011 (Lineer kızak arabası) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. CN-5011 Lineer kızak arabasında mekanik hasar veya sıkışma olup olmadığını gözle kontrol edin.
3. CN-5008 Eksen servo motorunu kontrol edin.
4. CN-5009 Eksen servo sürücüsü bağlantılarını ve parametrelerini inceleyin.
5. Hasarlı parçaları üretici talimatlarına uygun şekilde değiştirin.

### C-507: Z ekseni konum sapması

**Önem derecesi:** Yüksek

**Belirtiler:** Makine Z ekseninde konum sapması hatası verir ve operasyonu durdurur. İş parçasında ölçü kaçıklıkları veya eksen hareketinde hassasiyet kaybı gözlemlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Bilyalı vida somunu boşluk yapmış | En olası (yaklaşık %50) | CN-5010 (Bilyalı vida somunu) |
| Enkoder arızalı | Olası (yaklaşık %30) | GN-9019 (Enkoder 1024 ppr) |
| Eksen kalibrasyonu bozuk | Daha az olası (yaklaşık %20) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. CN-5010 Bilyalı vida somunu mekanik boşluk açısından kontrol edin.
3. GN-9019 Enkoder 1024 ppr bağlantılarını ve donanımsal durumunu inceleyin.
4. Eksen kalibrasyonunu üretici değerine göre kontrol edin ve gerekirse yeniden kalibre edin.

### C-508: Eksen limit switch tetiklendi

**Önem derecesi:** Orta

**Belirtiler:** Eksen hareketleri aniden durur ve ekranda limit switch tetiklendi uyarısı belirir. Ekseni manuel olarak güvenli bölgeye hareket ettirmek mümkün olmayabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Limit switch arızalı | En olası (yaklaşık %50) | CN-5012 (Eksen limit switch) |
| Program hatası, eksen sınırı aşıldı | En olası (yaklaşık %50) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. CN-5012 Eksen limit switch fiziksel durumunu ve kablo bağlantılarını kontrol edin.
3. Program kodlarını ve eksen hareket sınırlarını gözden geçirerek program hatası olup olmadığını inceleyin.
4. Switch üzerinde mekanik sıkışma veya hasar olup olmadığını doğrulayın.

### C-509: Merkezi yağlama basıncı düşük

**Önem derecesi:** Orta

**Belirtiler:** Merkezi yağlama basıncı düşük uyarısı alınır ve tezgah emniyet gereği çalışmayı durdurur. Kızaklarda ve yataklarda yetersiz yağlanma izleri görülebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Merkezi yağlama pompası arızalı | En olası (yaklaşık %45) | CN-5013 (Merkezi yağlama pompası) |
| Yağlama dağıtım bloğu tıkalı | Olası (yaklaşık %30) | CN-5014 (Yağlama dağıtım bloğu) |
| Yağlama yağı bitmiş | Olası (yaklaşık %25) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Sistem enerjisini kesin ve basınçlı hatlardaki basıncı boşaltın.
2. Yağlama deposundaki yağ seviyesini kontrol edin, bitmişse tamamlayın.
3. CN-5013 Merkezi yağlama pompası çalışma durumunu ve basınç çıkışını test edin.
4. CN-5014 Yağlama dağıtım bloğu üzerinde tıkanıklık olup olmadığını kontrol edin.

### C-510: Soğutma sıvısı seviyesi düşük

**Önem derecesi:** Düşük

**Belirtiler:** Soğutma sıvısı seviyesi düşük alarmı ekranda görünür. İşleme sırasında kesici takım ve iş parçasında yetersiz soğutma gözlemlenir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Soğutma sıvısı eksilmiş | En olası (yaklaşık %70) | CN-5016 (Soğutma sıvısı konsantresi 20 L) |
| Seviye sensörü arızalı | Olası (yaklaşık %30) | GN-9004 (Endüktif yaklaşım sensörü M12) |

**Kontrol ve giderme adımları**

1. Tezgah enerjisini güvenli duruma getirin.
2. Soğutma sıvısı seviyesini kontrol edin, eksilmişse CN-5016 Soğutma sıvısı konsantresi 20 L kullanarak seviyeyi tamamlayın.
3. GN-9004 Endüktif yaklaşım sensörü M12 fiziksel konumunu ve kablolamasını kontrol edin.
4. Seviye sensörünün sinyal çıkışını üretici değerine göre test edin.

### C-511: Soğutma sıvısı pompası aşırı akım

**Önem derecesi:** Orta

**Belirtiler:** Soğutma sıvısı pompası aşırı akım hatası nedeniyle sistem durur. Pompa motoru devre kesici atabilir veya aşırı ısınma yapabilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Soğutma sıvısı pompası arızalı | En olası (yaklaşık %60) | CN-5015 (Soğutma sıvısı pompası) |
| Pompa emişine talaş girmiş | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. Pompa emiş hattında ve ızgarasında talaş birikmesi olup olmadığını kontrol edin, temizleyin.
3. CN-5015 Soğutma sıvısı pompası elektrik bağlantılarını ve sargı direncini üretici değerine göre ölçün.
4. Pompa milinde mekanik bir sıkışma olup olmadığını manuel olarak kontrol edin.

### C-512: Talaş konveyörü sıkıştı

**Önem derecesi:** Düşük

**Belirtiler:** Talaş konveyörü durur ve aşırı akım veya sıkışma alarmı oluşur. Konveyör gövdesinden anormal sesler gelebilir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Konveyöre uzun talaş sarmış | En olası (yaklaşık %60) | Parça gerekmez (ayar, temizlik veya kontrol) |
| Talaş konveyörü motoru arızalı | En olası (yaklaşık %40) | CN-5017 (Talaş konveyörü motoru) |

**Kontrol ve giderme adımları**

1. Makinenin enerjisini kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. Konveyörün tahrik bölgesine vekanallarına uzun talaş sarıp sarılmadığını kontrol edin, sarılan talaşları temizleyin.
3. CN-5017 Talaş konveyörü motoru ve redüktör bağlantılarını inceleyin.
4. Motorun mekanik serbestliğini ve fren sistemini üretici değerine göre kontrol edin.

### C-513: Kapı emniyet kilidi hatası

**Önem derecesi:** Orta

**Belirtiler:** Tezgah kapısı kapatılmasına rağmen CNC kontrol ünitesinde kapı emniyet kilidi hatası uyarısı alınır. Makine döngü başlangıcına izin vermez ve eksen hareketleri durur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kapı emniyet kilidi arızalı | En olası (yaklaşık %60) | CN-5018 (Kapı emniyet kilidi) |
| Kapı hizası bozuk | En olası (yaklaşık %40) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Önce ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. Kapı hizasının bozuk olup olmadığını gözle kontrol edin ve gerekirse mekanik ayar yapın.
3. CN-5018 Kapı emniyet kilidi bileşenini ve kablo bağlantılarını fiziksel olarak kontrol edin.
4. Gerekirse arızalı olan CN-5018 Kapı emniyet kilidi parçasını üretici değerine göre yenisiyle değiştirin.

### C-514: CNC kontrol ünitesi batarya zayıf

**Önem derecesi:** Düşük

**Belirtiler:** CNC kontrol ekranında batarya zayıf alarmı görünür. Tezgah çalışmaya devam eder ancak kontrol ünitesi parametrelerinin kaybolma riski oluşur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Kontrol ünitesi bataryası bitmek üzere | En olası (yaklaşık %100) | CN-5019 (CNC kontrol ünitesi bataryası) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme prosedürünü uygulayın.
2. CNC kontrol ünitesi kabinini açarak batarya yuvasına ulaşın.
3. Mevcut CN-5019 CNC kontrol ünitesi bataryasını yuvadan çıkarın.
4. Yeni CN-5019 CNC kontrol ünitesi bataryasını kutuplarına dikkat ederek takın.
5. Sistemi enerjilendirip alarmın kalktığını kontrol edin.

### C-515: Takım ölçme probu hatası

**Önem derecesi:** Orta

**Belirtiler:** Takım boyu ölçüm döngüsünde tezgah hata vererek durur ve prob ölçüm işlemini tamamlayamaz. Ekranda takım ölçme probu hatası kodu belirir.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Takım boy ölçme probu arızalı | En olası (yaklaşık %50) | CN-5023 (Takım boy ölçme probu) |
| Prob üzerinde talaş veya sıvı birikmiş | En olası (yaklaşık %50) | Parça gerekmez (ayar, temizlik veya kontrol) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. CN-5023 Takım boy ölçme probu üzerinde ve çevresinde biriken talaş veya sıvı olup olmadığını kontrol edin.
3. Prob yüzeyini uygun temizleyici ile temizleyerek yabancı maddeleri uzaklaştırın.
4. CN-5023 Takım boy ölçme probunun kablo ve soket bağlantılarını kontrol edin.
5. Sorun devam ederse CN-5023 Takım boy ölçme probunu üretici talimatlarına göre değiştirin.

### C-516: Hidrolik ünite basınç düşük

**Önem derecesi:** Orta

**Belirtiler:** Hidrolik ünite basınç düşüklüğü nedeniyle tezgah hidrolik kenetleme ve çalışma fonksiyonlarını durdurur. Ekranda basınç arızası uyarısı görülür.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Basınç şalteri arızalı | En olası (yaklaşık %40) | CN-5022 (Hidrolik ünite basınç şalteri) |
| Hidrolik yağ seviyesi düşük | Olası (yaklaşık %35) | GN-9002 (Hidrolik yağ HLP 46, 20 L) |
| Hidrolik filtre tıkalı | Olası (yaklaşık %25) | GN-9015 (Hidrolik dönüş filtresi elemanı) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin, hidrolik sistemi durdurun ve basıncı tamamen boşaltarak kilitleme-etiketleme yapın.
2. Hidrolik yağ seviyesini kontrol edin, gerekirse GN-9002 Hidrolik yağ HLP 46, 20 L ile seviyeyi tamamlayın.
3. GN-9015 Hidrolik dönüş filtresi elemanını kontrol edin, tıkalı ise yenisiyle değiştirin.
4. CN-5022 Hidrolik ünite basınç şalteri bağlantılarını ve ayarlarını kontrol edin.
5. Şalter arızalı ise CN-5022 Hidrolik ünite basınç şalterini üretici değerine göre değiştirin.

### C-517: Eksen körüklerinde yırtılma

**Önem derecesi:** Düşük

**Belirtiler:** Eksen kızakları üzerinde görsel inceleme yapıldığında koruyucu körüklerde fiziksel deformasyon veya yırtıklar fark edilir. Kızak yataklarına talaş veya sıvı sızma riski oluşur.

**Olası nedenler**

| Neden | Olasılık | Gerekli parça |
|---|---|---|
| Hava körüğü seti yırtılmış | En olası (yaklaşık %100) | CN-5021 (Hava körüğü seti (eksen koruma)) |

**Kontrol ve giderme adımları**

1. Ana enerjiyi kesin ve kilitleme-etiketleme uygulayın.
2. Eksen koruma körüklerinin durumunu gözle inceleyerek CN-5021 Hava körüğü seti (eksen koruma) üzerindeki yırtık yerleri tespit edin.
3. Hasarlı CN-5021 Hava körüğü seti (eksen koruma) bileşenini eksen üzerinden sökün.
4. Kızak yataklarını olası talaş ve sıvılardan arındırarak temizleyin.
5. Yeni CN-5021 Hava körüğü seti (eksen koruma) parçasını üretici talimatlarına uygun şekilde monte edin.
