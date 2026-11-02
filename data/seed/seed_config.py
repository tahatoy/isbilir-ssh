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
