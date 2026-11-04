"""Embedding disk önbelleği (SQLite).

Aynı metin aynı modelle bir kez embed edilir; sonraki isteklerde vektör diskten okunur ve Gemini'ye
para ödenmez. En çok değerlendirmede işe yarar: 218 soru her çalıştırmada aynıdır, ilk çalıştırmadan
sonra embedding maliyeti sıfırdır. Canlıda da sık sorulan sorgular için tasarruf sağlar.

Anahtar = model + görev tipi + boyut + metin. Model değişirse eski vektörler kullanılmaz.
C# karşılığı: IDistributedCache'in dosya tabanlı basit bir hali.
Kapatmak için .env: EMBEDDING_CACHE=off
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading

from common.config import REPO_ROOT

CACHE_PATH = REPO_ROOT / "data" / ".cache" / "embeddings.sqlite"


class EmbeddingCache:
    def __init__(self) -> None:
        self.enabled = (os.getenv("EMBEDDING_CACHE") or "on").lower() != "off"
        self._lock = threading.Lock()
        self._conn: sqlite3.Connection | None = None
        if self.enabled:
            CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(CACHE_PATH, check_same_thread=False)
            self._conn.execute("CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector TEXT NOT NULL)")
            self._conn.commit()

    @staticmethod
    def key(model: str, task_type: str, dim: int, text: str) -> str:
        return hashlib.sha256(f"{model}|{task_type}|{dim}|{text}".encode("utf-8")).hexdigest()

    def get_many(self, keys: list[str]) -> dict[str, list[float]]:
        if not self._conn or not keys:
            return {}
        found: dict[str, list[float]] = {}
        with self._lock:
            for i in range(0, len(keys), 500):
                part = keys[i:i + 500]
                rows = self._conn.execute(
                    f"SELECT key, vector FROM embeddings WHERE key IN ({','.join('?' * len(part))})", part).fetchall()
                found.update({k: json.loads(v) for k, v in rows})
        return found

    def put_many(self, items: dict[str, list[float]]) -> None:
        if not self._conn or not items:
            return
        with self._lock:
            self._conn.executemany("INSERT OR REPLACE INTO embeddings (key, vector) VALUES (?, ?)",
                                   [(k, json.dumps(v)) for k, v in items.items()])
            self._conn.commit()
