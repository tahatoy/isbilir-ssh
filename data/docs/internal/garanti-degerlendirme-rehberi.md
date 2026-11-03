---
title: Garanti Değerlendirme Rehberi
doc_type: internal_guide
model: null
allowed_roles:
- WarrantySpecialist
- SshManager
- SystemAdmin
version: '1.3'
generated_by: gemini-3.5-flash-lite
---

# Garanti Değerlendirme Rehberi (İç Kullanım)

## Amaç
Bu rehber, Anadolu Makina A.Ş. garanti uzmanlarının gelen garanti taleplerini standart adımlarla hızlı ve doğru şekilde değerlendirmesini sağlar.

## Değerlendirme Adımları
Garanti uzmanı talepleri sırasıyla şu adımlarla inceler:

1. **Süre ve Model Kontrolü:** Makinenin seri numarasından satış tarihi ve model garanti süresi kontrol edilir. Süre dolduysa talep doğrudan reddedilir.
2. **Teşhis İncelemesi:** Servis kaydındaki arıza teşhisi incelenir. Üretim veya malzeme kaynaklı arızalar onaylanır.
3. **Kullanım Hatası Tespiti:** Arızanın kullanım kaynaklı olup olmadığı kontrol edilir. Kullanım kaynaklı nedenler reddedilir.
4. **İşçilik Değerlendirmesi:** Parça değişimi olmayan ancak garanti süresi içindeki işler için işçilik garanti kapsamında değerlendirilir.
5. **Şüpheli Durumlar:** Emin olunamayan durumlarda "İnceleme gerekli" kararı verilir ve ilgili parça merkeze istenir.
6. **Sisteme Kayıt:** Alınan her karar gerekçesiyle birlikte sisteme kaydedilir.

## Ret Gerekçeleri
Aşağıdaki durumlarda garanti talepleri kesin olarak reddedilir:
* Operatör kullanım hatası.
* Program hatası nedeniyle eksen sınırının aşılması.
* Acil stop butonunun basılı bırakılması.
* Konveyöre uzun talaş sarması.
* Uygun olmayan film veya yağ kullanımı.
* Yanlış kesme parametresi.
* Yüksek basınçta uzun süre çalışma.

## Örnek Kararlar
1. **Onay:** Garanti süresi içinde malzeme hatası nedeniyle çatlayan mil. Gerekçe: Üretim kusuru.
2. **Ret:** Garanti süresi içinde yanlış kesme parametresi yüzünden kırılan takım tutucu. Gerekçe: Kullanım hatası.
3. **Ret:** Süresi dolmuş makinede acil stop butonunun basılı bırakılması nedeniyle oluşan duruş. Gerekçe: Garanti süresi bitmiş ve kullanım hatası.
4. **İnceleme Gerekli:** Garanti süresi içinde arızalanan ancak iç yapısı sahada teşhis edilemeyen elektronik kart. Gerekçe: Parça merkeze istenmiştir.
5. **Onay (İşçilik):** Parça değişimi yapılmayan, garanti kapsamındaki hidrolik ayar işçiliği. Gerekçe: Üretim ayar hatası, parça değişimsiz işçilik onayı.

## Kayıt Kuralları
* Her garanti talebi mutlaka bir gerekçe ile sisteme girilmelidir.
* Ret kararlarında yukarıdaki ret gerekçelerinden biri açıkça belirtilmelidir.
* "İnceleme gerekli" kararlarında parçanın merkeze sevk takip numarası sisteme işlenmelidir.
