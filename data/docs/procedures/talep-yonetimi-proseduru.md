---
title: Talep Yönetimi Prosedürü
doc_type: procedure
model: null
allowed_roles:
- CustomerRep
- FieldTechnician
- WarrantySpecialist
- SshManager
- SystemAdmin
version: '3.0'
generated_by: gemini-3.5-flash-lite
---

# Talep Yönetimi Prosedürü

## Amaç ve Kapsam
Bu prosedür, Anadolu Makina A.Ş. Satış Sonrası Hizmetler (SSH) birimine ulaşan müşteri taleplerinin alınması, sınıflandırılması, ilgili ekiplere yönlendirilmesi, müdahale edilmesi ve eskalasyon süreçlerini belirler.

## Talep Kategorileri
Talepler niteliğine göre beş ana kategoriye ayrılır:
* **Arıza:** Makinanın çalışmasını engelleyen durumsal bozulmalar. *Örnek:* Hidrolik basınç kaybı nedeniyle makinanın durması.
* **Garanti:** Garanti süresi içinde çıkan imalat veya malzeme kaynaklı sorunlar. *Örnek:* Yeni montajlanan pompadan yağ sızması.
* **Yedek Parça:** Bakım veya onarım için parça siparişi veya fiyat talebi. *Örnek:* Keçe seti ve filtre talebi.
* **Şikayet:** Hizmet veya ürün kalitesinden duyulan memnuniyetsizlikler. *Örnek:* Servis ekibinin randevu saatine geç gelmesi.
* **Diğer:** Genel bilgi, eğitim veya doküman talepleri. *Örnek:* Kullanım kılavuzu temini.

## Öncelik Belirleme
Taleplerin öncelik seviyeleri hata kodu, emniyet riski ve operasyonel duruma göre belirlenir.

| Öncelik Seviyesi | Tanım ve Kriterler |
| :--- | :--- |
| **Acil** | Üretim durdu, emniyet riski var veya Kritik önem dereceli hata kodu alındı. |
| **Yüksek** | Yüksek önem dereceli hata kodu alındı veya müşteri şikayeti var. |
| **Normal** | Orta önem dereceli hata kodu alındı veya yedek parça talebi iletildi. |
| **Düşük** | Düşük önem dereceli hata kodu alındı veya bilgi talebi yapıldı. |

## Yönlendirme Kuralları
Gelen talepler içeriklerine göre ilgili birimlere aktarılır:
* **Arıza ve Garanti Talepleri:** Müşterinin bulunduğu bölgedeki 'Saha Servis - <Bölge>' ekibine yönlendirilir.
* **Yedek Parça Talepleri:** 'Yedek Parça' ekibine yönlendirilir.
* **Şikayetler:** 'Müşteri İlişkileri' ekibine yönlendirilir.

## Müdahale Süreleri ve Eskalasyon
Belirlenen öncelik seviyelerine göre müdahale süresi hedefleri aşağıdadır:
* **Acil:** 4 saat
* **Yüksek:** 1 iş günü
* **Normal:** 3 iş günü
* **Düşük:** 5 iş günü

**Eskalasyon:** Belirtilen hedef süreler içinde müdahale edilmeyen veya çözülemeyen talepler otomatik olarak SSH yöneticisine bildirilir.

## Kayıt Kuralları
Talep metni sisteme girilirken şu kurallara uyulur:
* Talep metninden makinanın **seri numarası** ve **hata kodu** çıkarılarak ilgili alanlara kaydedilir.
* Talep metninde seri numarası bulunmuyorsa, kayıt açılmadan önce müşteriden seri numarası talep edilir. 
* Müdahale ve saha çalışmaları sırasında güvenlik kurallarına uyulmalı; gerekli durumlarda enerji kesilmeli, basınç boşaltılmalı ve kilitleme-etiketleme (LOTO) yapılmalıdır.
