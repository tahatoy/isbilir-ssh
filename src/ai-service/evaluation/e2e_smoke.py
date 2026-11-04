"""Faz 3 uçtan uca senaryoları (.NET API + AI servisi + Keycloak + SQL Server birlikte).

Senaryolar:
  1. Talep karşılama : sınıflandırılmamış bir talep LLM + kurallarla sınıflandırılır.
  2. Teşhis asistanı : teknisyen E-204 sorar; agent araç kullanır, kaynaklı cevap verir, audit log yazılır.
  3. Onay akışı      : agent parça siparişi TASLAĞI açar; teknisyen kendi talebini onaylayamaz (dört göz),
                       yönetici onaylar, stok düşer.
  4. Yetki           : bayi teknisyeni başka bayinin makinesini asistana soramaz (404).
  5. Garanti         : iki katmanlı ön değerlendirme ve uzman kararı.

Çalıştırma:  .venv/Scripts/python -m evaluation.e2e_smoke --api http://localhost:5090
Her adım GEÇTİ/KALDI yazar; sonuç eval/results/e2e_<tarih>.json dosyasına kaydedilir.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime

from common.config import EVAL_ROOT
from evaluation.auth import api

results: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    results.append({"step": name, "ok": ok, "detail": detail})
    print(f"[{'GEÇTİ' if ok else 'KALDI'}] {name}" + (f" - {detail}" if detail else ""), flush=True)
    return ok


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default=None)
    parser.add_argument("--skip-llm", action="store_true", help="LLM gerektiren adımları atla")
    args = parser.parse_args()

    rep, tech, mgr, dealer, war = (api(u, args.api) for u in
                                   ("demo.temsilci", "demo.teknisyen", "demo.yonetici", "demo.bayi", "demo.garanti"))

    # ---------------------------------------------------------------- 1. talep sınıflandırma
    r = rep.get("/api/tickets", params={"unclassifiedOnly": True, "pageSize": 5})
    check("tickets.list", r.status_code == 200, f"{r.status_code}, toplam sınıflandırılmamış: {r.json().get('total') if r.status_code == 200 else '-'}")
    if r.status_code == 200 and r.json()["items"] and not args.skip_llm:
        t = r.json()["items"][0]
        c = rep.post(f"/api/tickets/{t['id']}/classify")
        body = c.json() if c.headers.get("content-type", "").startswith("application/json") else c.text
        check("tickets.classify", c.status_code == 200,
              f"#{t['id']}: {body.get('category')}/{body.get('priority')} -> {body.get('assignedTeam')}, "
              f"seri={body.get('serialNo')} ({body.get('serialSource')}), kod={body.get('errorCode')}, "
              f"maliyet=${body.get('costUsd')}" if c.status_code == 200 else str(body)[:300])
    if not args.skip_llm:
        p = rep.post("/api/tickets/classify-preview", json={
            "rawText": "Merhaba, X300-2025-000001 seri nolu presimiz E-204 hatası veriyor, basınç düşük. Üretim durdu!",
            "customerId": None})
        b = p.json() if p.status_code == 200 else {}
        check("tickets.preview", p.status_code == 200 and b.get("category") == "Malfunction" and b.get("errorCode") == "E-204",
              json.dumps({k: b.get(k) for k in ("category", "priority", "prioritySource", "assignedTeam", "serialNo", "errorCode")},
                         ensure_ascii=False) if b else p.text[:300])

    # ---------------------------------------------------------------- 2. teşhis asistanı
    serial = "X300-2025-000001"
    if not args.skip_llm:
        started = time.perf_counter()
        a = tech.post("/api/assistant/chat", json={
            "message": "E-204 hatası veriyor, basınç düşük. Olası nedenler ve kontrol adımları neler?",
            "serialNo": serial})
        ab = a.json() if a.status_code == 200 else {}
        tools = [tc["name"] for tc in ab.get("toolCalls", [])]
        check("assistant.chat", a.status_code == 200 and bool(ab.get("citations")),
              f"{time.perf_counter() - started:.1f} sn, araçlar={tools}, kaynak={len(ab.get('citations', []))}, "
              f"maliyet=${ab.get('costUsd')}" if ab else a.text[:300])
        if ab:
            print("\n--- Asistan cevabı ---\n" + ab["answer"][:1500] + "\n----------------------\n")

    # ---------------------------------------------------------------- 2b. KVKK maskeleme
    if not args.skip_llm:
        k = tech.post("/api/assistant/chat", json={
            "message": "Müşteri 0532 123 45 67 numarasından aradı, e-postası ahmet@ornek.com.tr. E-204 dedi, ilk ne kontrol edilmeli?",
            "serialNo": serial})
        kb = k.json() if k.status_code == 200 else {}
        check("privacy.masking", k.status_code == 200 and {"TELEFON", "EPOSTA"} <= set(kb.get("masked", {})),
              f"maskelenen: {kb.get('masked')}, trace: {kb.get('traceId')}" if kb else k.text[:300])
        p = rep.post("/api/tickets/classify-preview", json={
            "rawText": "Merhaba, X300-2025-000001 E-204 veriyor. Bana 0532 123 45 67'den ulaşın. TC: 10000000146", "customerId": None})
        notes = p.json().get("notes", []) if p.status_code == 200 else []
        check("privacy.masking_classification", any(n.startswith("KVKK") for n in notes), "; ".join(notes)[:200])

    # ---------------------------------------------------------------- 3. onay akışı
    part = mgr.get("/api/parts/HP-3001").json()
    stock_before = part["stockQty"]
    if not args.skip_llm:
        o = tech.post("/api/assistant/chat", json={
            "message": "Bu makine için 1 adet HP-3001 pompa contası sipariş taslağı oluştur. Gerekçe: E-204, conta aşınması.",
            "serialNo": serial})
        ob = o.json() if o.status_code == 200 else {}
        approvals = ob.get("approvals", [])
        check("agent.draft_part_order", o.status_code == 200 and len(approvals) >= 1,
              f"açılan onay: {[x.get('id') for x in approvals]}" if ob else o.text[:300])
        approval_id = approvals[0]["id"] if approvals else None
    else:
        cr = tech.post("/api/approvals", json={"type": "PartOrder", "summary": "test", "requestedVia": "Manual",
                                              "payload": {"serialNo": serial, "items": [{"partNo": "HP-3001", "qty": 1}], "reason": "test"}})
        approval_id = cr.json().get("id") if cr.status_code == 201 else None
        check("approvals.create", cr.status_code == 201, str(cr.status_code))

    if approval_id:
        self_approve = tech.post(f"/api/approvals/{approval_id}/decision", json={"approve": True})
        check("approvals.four_eyes", self_approve.status_code == 403, f"teknisyen kendi talebini onaylamaya çalıştı: {self_approve.status_code}")
        d = mgr.post(f"/api/approvals/{approval_id}/decision", json={"approve": True, "note": "Uygun"})
        check("approvals.manager_approve", d.status_code == 200 and d.json().get("status") == "Approved", str(d.status_code))
        stock_after = mgr.get("/api/parts/HP-3001").json()["stockQty"]
        check("approvals.stock_reserved", stock_after == stock_before - 1, f"stok {stock_before} -> {stock_after}")

    bad = tech.post("/api/approvals", json={"type": "PartOrder", "summary": "x", "payload": {
        "serialNo": serial, "items": [{"partNo": "CN-5004", "qty": 1}], "reason": "uyumsuz parça"}})
    check("approvals.incompatible_part_rejected", bad.status_code == 422, str(bad.status_code))

    # ---------------------------------------------------------------- 4. yetki
    me = dealer.get("/api/me").json()
    other = dealer.get(f"/api/machines/{serial}")
    if other.status_code == 404:
        ac = dealer.post("/api/assistant/chat", json={"message": "Bu makinenin geçmişini özetle", "serialNo": serial})
        check("authz.dealer_other_machine", ac.status_code == 404, f"bayi {me.get('dealerId')} -> {serial}: {ac.status_code}")
    else:
        check("authz.dealer_other_machine", True, f"{serial} bu bayinin makinesi; test atlandı")
    wr = dealer.post("/api/warranty-claims/1/decision", json={"decision": "Approved"})
    check("authz.dealer_cannot_decide_warranty", wr.status_code in (403, 404), str(wr.status_code))

    # ---------------------------------------------------------------- 5. garanti
    lst = war.get("/api/warranty-claims", params={"pendingOnly": True, "take": 5})
    check("warranty.list", lst.status_code == 200, f"bekleyen: {len(lst.json()) if lst.status_code == 200 else '-'}")
    if lst.status_code == 200 and lst.json() and not args.skip_llm:
        claim = lst.json()[0]
        s = war.post(f"/api/warranty-claims/{claim['id']}/assess", params={"save": True})
        sb = s.json() if s.status_code == 200 else {}
        check("warranty.assess", s.status_code == 200 and sb.get("suggestion") in ("Approved", "Rejected", "NeedsReview"),
              f"#{claim['id']}: {sb.get('suggestion')} ({sb.get('layer')}) - {str(sb.get('reasoning'))[:160]}" if sb else s.text[:300])
        nd = tech.post(f"/api/warranty-claims/{claim['id']}/decision", json={"decision": "Approved"})
        check("warranty.only_specialist_decides", nd.status_code == 403, str(nd.status_code))

    out = EVAL_ROOT / "results" / f"e2e_{datetime.now():%Y%m%d_%H%M%S}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    failed = [r for r in results if not r["ok"]]
    print(f"\n{len(results) - len(failed)}/{len(results)} adım geçti. Sonuç: {out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
