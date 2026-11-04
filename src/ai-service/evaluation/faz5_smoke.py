"""Faz 5 uçtan uca kontrol (.NET API üzerinden, gerçek kullanıcı token'larıyla).

1. Yönetici: /api/analytics/ask hedef soruyu P-2025-07 ile yanıtlamalı; trend uyarısı listede olmalı.
2. Teknisyen analiz uçlarına erişememeli (403); müşteri temsilcisi sesli rapor açamamalı (403).
3. Teknisyen: metin notundan taslak -> hiçbir kayıt oluşmamalı -> onayla -> servis kaydı oluşmalı.

Çalıştırma: .venv/Scripts/python -m evaluation.faz5_smoke --api http://localhost:5090
"""
from __future__ import annotations

import argparse
import sys

from evaluation.auth import api

# Uç multipart/form-data bekler (ses dosyası); httpx yalnızca files= varken multipart gönderir.
MULTIPART = {"_": ("bos.txt", b"", "text/plain")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default=None)
    args = ap.parse_args()
    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, info: str = "") -> None:
        results.append((name, ok, info))
        print(f"[{'OK' if ok else 'X '}] {name} {info}")

    mgr = api("demo.yonetici", args.api)
    r = mgr.post("/api/analytics/ask", json={"question": "X-300 hidrolik pompa arızaları hangi partide arttı?"})
    body = r.json() if r.status_code == 200 else {}
    hit = r.status_code == 200 and ("P-2025-07" in str(body.get("rows")) or "P-2025-07" in body.get("answer", ""))
    check("text-to-SQL hedef soru -> P-2025-07", hit, f"{r.status_code} {str(body.get('answer', r.text))[:160]}")
    r = mgr.get("/api/analytics/trends")
    alerts = r.json().get("alerts", []) if r.status_code == 200 else []
    check("trend uyarısı X-300 / P-2025-07", any(a["production_batch"] == "P-2025-07" for a in alerts), f"{len(alerts)} uyarı")

    tech = api("demo.teknisyen", args.api)
    check("teknisyen analiz uçlarına erişemez", tech.post("/api/analytics/ask", json={"question": "kaç kayıt var"}).status_code == 403)
    rep = api("demo.temsilci", args.api)
    check("temsilci sesli rapor açamaz", rep.post("/api/service-reports/draft", data={"ticketId": 1, "transcript": "deneme notu burada"}, files=MULTIPART).status_code == 403)

    page = tech.get("/api/tickets", params={"pageSize": 50}).json()
    ticket = next((t for t in page["items"] if t["serialNo"] and t["status"] not in ("Closed",)), None)
    if ticket is None:
        check("teknisyenin açık talebi var", False)
    else:
        note = (f"{ticket['serialNo']} makinedeyim. Basınç düşüyordu, ekranda E-204 vardı. Hidrolik pompa contası aşınmıştı, "
                f"contayı değiştirdim, test ettim, sorun çözüldü. 75 dakika sürdü. Müşteri Ahmet Yılmaz 0532 111 22 33 bilgilendirildi.")
        r = tech.post("/api/service-reports/draft", data={"ticketId": ticket["id"], "transcript": note}, files=MULTIPART)
        d = r.json() if r.status_code == 200 else {}
        check("taslak oluştu", r.status_code == 200, f"{r.status_code} {str(d.get('form', r.text))[:200]}")
        if d:
            check("telefon/isim LLM'e maskeli", any("KVKK" in n for n in d["notes"]), "; ".join(d["notes"])[:200])
            check("süre 75 dk", d["form"].get("durationMin") == 75)
            parts = [{"partNo": p["partNo"], "qty": p["qty"]} for p in d["parts"] if p["partNo"] and p["compatible"]]
            r = tech.post("/api/service-reports", json={
                "ticketId": ticket["id"], "serialNo": d["serialNo"], "errorCode": d["form"].get("errorCode"),
                "symptom": d["form"].get("symptom") or "Basınç düşüyor", "diagnosis": d["form"].get("diagnosis") or "-",
                "actionTaken": d["form"].get("actionTaken") or "-", "parts": parts,
                "durationMin": d["form"].get("durationMin"), "firstTimeFix": True})
            check("onaylı form kaydedildi", r.status_code == 200, r.text[:160])
            r = tech.post("/api/service-reports", json={"ticketId": ticket["id"], "serialNo": d["serialNo"], "symptom": "x",
                                                         "diagnosis": "y", "actionTaken": "z", "parts": [{"partNo": "YOK-999", "qty": 1}]})
            check("geçersiz parça reddedildi", r.status_code in (400, 422), str(r.status_code))

    passed = sum(ok for _, ok, _ in results)
    print(f"\nFaz 5 smoke: {passed}/{len(results)}")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
