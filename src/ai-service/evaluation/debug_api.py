"""Geliştirme: API uçlarını gerçek token'la çağırıp süre ve durum kodunu yazar."""
import sys
import time

from evaluation.auth import api

client = api(sys.argv[1] if len(sys.argv) > 1 else "demo.yonetici", "http://localhost:5090", timeout=90)
for path in sys.argv[2:] or ["/api/me", "/api/dashboard"]:
    t = time.perf_counter()
    try:
        r = client.get(path)
        print(f"{path}: {r.status_code} {time.perf_counter() - t:.1f}s {r.text[:300]}")
    except Exception as exc:  # noqa: BLE001
        print(f"{path}: HATA {time.perf_counter() - t:.1f}s {exc!r}")
