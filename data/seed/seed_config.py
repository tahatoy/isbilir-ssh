"""Seed verisi ayarları. Sayıları buradan değiştir; SEED sabit kaldıkça çıktı hep aynıdır."""
from datetime import date

SEED = 42

DEALER_COUNT = 20
CUSTOMER_COUNT = 500
MACHINE_COUNT = 1800

# Modellerin satış payı (catalog.yaml'daki kodlarla aynı olmalı)
MODEL_SHARE = {"X-100": 0.35, "X-300": 0.25, "H-500": 0.20, "P-200": 0.20}

SALES_START = date(2023, 1, 1)
SALES_END = date(2026, 9, 30)

# Gizli trend (Adım 1.5c): bu partideki X-300'lerde hidrolik pompa contası arızası artacak.
TREND_MODEL = "X-300"
TREND_BATCH = "P-2025-07"
TREND_BATCH_MIN_MACHINES = 45

# Rol başına iç kullanıcı sayısı (bayi teknisyenleri bayi başına ayrıca üretilir)
INTERNAL_USERS = {
    "CustomerRep": 6,
    "FieldTechnician": 15,
    "WarrantySpecialist": 3,
    "SshManager": 2,
    "SystemAdmin": 1,
}
DEALER_TECHNICIANS_PER_DEALER = 2

# Bölgeler ve şehirler: bayiler bölgelere, müşteriler bayinin bölgesindeki şehirlere dağılır.
REGIONS = {
    "Marmara": ["İstanbul", "Kocaeli", "Bursa", "Tekirdağ", "Sakarya", "Balıkesir"],
    "Ege": ["İzmir", "Manisa", "Denizli", "Aydın", "Uşak"],
    "İç Anadolu": ["Ankara", "Konya", "Kayseri", "Eskişehir", "Sivas"],
    "Akdeniz": ["Antalya", "Mersin", "Adana", "Hatay", "Isparta"],
    "Karadeniz": ["Samsun", "Trabzon", "Zonguldak", "Ordu"],
    "Güneydoğu Anadolu": ["Gaziantep", "Şanlıurfa", "Diyarbakır"],
    "Doğu Anadolu": ["Erzurum", "Malatya", "Elazığ"],
}
# Bayi sayısının bölgelere dağılımı (toplamı DEALER_COUNT olmalı)
DEALERS_PER_REGION = {
    "Marmara": 6, "Ege": 4, "İç Anadolu": 3, "Akdeniz": 3,
    "Karadeniz": 2, "Güneydoğu Anadolu": 1, "Doğu Anadolu": 1,
}

# ---------------------------------------------------------------- Adım 1.5c: operasyon verisi
# Veri setinin "bugünü": talepler bu tarihe kadar üretilir.
DATA_END = date(2026, 10, 31)

# Makina başına aylık ortalama arıza olasılığı (model bazında)
MONTHLY_FAILURE_RATE = {"X-100": 0.075, "X-300": 0.085, "H-500": 0.07, "P-200": 0.08}

# Mevsimsel desen: yaz aylarında aşırı ısınma hataları artar
SUMMER_MONTHS = {6, 7, 8}
SUMMER_CODES = {"K-101", "E-201", "C-501", "P-202"}
SUMMER_MULTIPLIER = 3.0

# Gizli trend: TREND_BATCH partisindeki X-300'lerde bu tarihten itibaren ek pompa contası arızası
TREND_START = date(2026, 5, 1)
TREND_CODE = "E-204"
TREND_CAUSE = "Hidrolik pompa contası aşınmış"
TREND_EXTRA_MONTHLY_RATE = 0.22

# Arızaya bağlı olmayan talepler (toplam talep sayısına oranı)
SPARE_PART_TICKET_SHARE = 0.06
COMPLAINT_TICKET_SHARE = 0.03

# Son günlerde gelen talepler henüz sınıflandırılmamış olur (AI'ın işi)
UNCLASSIFIED_LAST_DAYS = 10
# Son günlerde açılan servis kayıtları henüz kapanmamış olur
OPEN_RECORD_LAST_DAYS = 12
# Son haftalardaki garanti talepleri karar bekler
PENDING_WARRANTY_LAST_DAYS = 21
