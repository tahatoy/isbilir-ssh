# ADR-0001: Yetki ve onay kararları LLM'de değil, .NET'te

**Durum:** Kabul edildi (Kasım 2026)

**Bağlam:** Agent araç çağırabiliyor (makine, servis geçmişi, sipariş). LLM'e "bu kullanıcı bayi, başka bayiyi
gösterme" demek prompt injection'a açık ve test edilemez bir güvence.

**Karar:** Agent veritabanına doğrudan gitmez; iş verisini kullanıcının token'ıyla .NET API'sinden alır. Satır bazlı
yetki EF sorgusunda (`DataScope.VisibleTo`). Yazma araçları işlem yapmaz, `ApprovalRequests`'e kayıt açar; onay
politikası (`ApprovalPolicy`) ve dört göz ilkesi C#'ta, birim testli.

**Sonuç:** Yetki tek yerde ve test edilebilir (560 kontrol, 0 sızıntı). Bedeli: her araç için bir API ucu ve fazladan
HTTP çağrısı (~20-50 ms).
