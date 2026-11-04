"""Gemini istemcisi: metin üretimi ve embedding.

Yeniden deneme (retry) mantığı: 503 (yoğunluk) ve 429 (kota) hatalarında artan aralıklarla
tekrar dener; ana model art arda hata verirse yedek modele geçer. 400/401/403/404 hataları
tekrar denenmez, çünkü tekrar denemek işe yaramaz.
"""
from __future__ import annotations

import json
import logging
import math
import random
import time
from dataclasses import dataclass, field
from functools import lru_cache

from google import genai
from google.genai import types

from common.config import get_settings
from common.embedding_cache import EmbeddingCache

EMBED_BATCH_SIZE = 50
GENERATE_TIMEOUT_MS = 60_000
EMBED_TIMEOUT_MS = 20_000
log = logging.getLogger("gemini")
NON_RETRYABLE = {400, 401, 403, 404}


class DailyQuotaExceeded(RuntimeError):
    """Günlük kota bitti (ör. ücretsiz katmanda günde 1000 embedding isteği). Beklemek işe yaramaz;
    saatlerce sürer. Bu yüzden yeniden denemeden hemen yukarı fırlatılır, betik temiz şekilde durur."""


@dataclass
class Usage:
    """Bir çağrının token kullanımı ve hangi modelle yapıldığı (audit log ve maliyet için)."""
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: int = 0


@dataclass
class GenerationResult:
    text: str
    usage: Usage


def l2_normalize(vector: list[float]) -> list[float]:
    """768 boyutlu Gemini embedding'leri normalize edilmiş gelmez; kosinüs benzerliği için normalize edilir."""
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


class GeminiClient:
    def __init__(self) -> None:
        s = get_settings()
        # SDK'nın kendi yeniden denemesi kapatılır (attempts=1): yeniden denemeyi aşağıdaki _with_retry
        # yapar ve her denemeyi loglar. İkisi birden açıkken (SDK 5 x bizim 6 deneme x 120 sn zaman
        # aşımı) tek bir takılan istek dakikalarca sessizce bekliyordu.
        no_sdk_retry = types.HttpRetryOptions(attempts=1)
        self._client = genai.Client(api_key=s.gemini_api_key, http_options=types.HttpOptions(
            timeout=GENERATE_TIMEOUT_MS, retry_options=no_sdk_retry))
        self._embed_client = genai.Client(api_key=s.gemini_api_key, http_options=types.HttpOptions(
            timeout=EMBED_TIMEOUT_MS, retry_options=no_sdk_retry))
        self.model = s.gemini_model
        self.fallback_model = s.gemini_fallback_model
        self.embedding_model = s.embedding_model
        self.embedding_dim = s.embedding_dim
        self._cache = EmbeddingCache()
        self.stats = {"embed_api_texts": 0, "embed_cache_hits": 0}   # maliyet takibi için sayaç

    # ------------------------------------------------------------------ yardımcı
    def _with_retry(self, call, attempts: int = 6, label: str = "gemini"):
        """call(model) fonksiyonunu yeniden deneme mantığıyla çalıştırır. Her başarısız deneme
        loglanır; böylece "takıldı" sanılan durumda gerçekte ne olduğu terminalde görünür."""
        failures = 0
        for attempt in range(attempts):
            model = self.fallback_model if (self.fallback_model and failures >= 3) else self.model
            try:
                return call(model), model
            except Exception as exc:
                code = getattr(exc, "code", None)
                if code in NON_RETRYABLE:
                    raise
                if code == 429 and "PerDay" in str(exc):
                    raise DailyQuotaExceeded(
                        "Gemini günlük kotası doldu (ücretsiz katman). Yapılan kısım kaydedildi; kota "
                        "sıfırlanınca aynı komutla devam edebilir ya da faturalandırmayı açabilirsiniz.") from exc
                if code == 429 and "spending cap" in str(exc).lower():
                    # Aylık harcama limiti: beklemek işe yaramaz, limit AI Studio'dan artırılmalı.
                    raise DailyQuotaExceeded(
                        "Gemini projesinin AYLIK HARCAMA LİMİTİ doldu. https://ai.studio/spend adresinden "
                        "limiti artırın; ardından aynı komutla devam edebilirsiniz.") from exc
                failures += 1
                if attempt == attempts - 1:
                    raise
                base = 5 if code in (429, 503) else 2
                wait = min(30, base * 2 ** attempt) + random.uniform(0, 1)
                log.warning("%s denemesi %d/%d başarısız (%s: %s). %.0f sn sonra tekrar.", label, attempt + 1,
                            attempts, code or type(exc).__name__, str(exc)[:200], wait)
                time.sleep(wait)
        raise RuntimeError("unreachable")

    # ------------------------------------------------------------------ üretim
    def generate(self, prompt: str, system: str, json_mode: bool = False,
                 temperature: float = 0.2) -> GenerationResult:
        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            response_mime_type="application/json" if json_mode else "text/plain",
        )
        started = time.perf_counter()
        response, model = self._with_retry(
            lambda m: self._client.models.generate_content(model=m, contents=prompt, config=config))
        meta = getattr(response, "usage_metadata", None)
        usage = Usage(
            model=model,
            input_tokens=getattr(meta, "prompt_token_count", 0) or 0,
            output_tokens=getattr(meta, "candidates_token_count", 0) or 0,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )
        return GenerationResult(text=(response.text or "").strip(), usage=usage)

    def generate_json(self, prompt: str, system: str, temperature: float = 0.1):
        result = self.generate(prompt, system, json_mode=True, temperature=temperature)
        return json.loads(result.text), result.usage

    # ------------------------------------------------------------------ embedding
    def embed(self, texts: list[str], task_type: str, attempts: int = 6) -> list[list[float]]:
        """task_type: belgeler için RETRIEVAL_DOCUMENT, sorgular için RETRIEVAL_QUERY.
        Aynı model iki farklı amaçla eğitildiği için doğru tipi vermek arama kalitesini artırır.
        Önce disk önbelleğine bakılır; yalnızca önbellekte olmayan metinler API'ye gider."""
        keys = [EmbeddingCache.key(self.embedding_model, task_type, self.embedding_dim, t) for t in texts]
        cached = self._cache.get_many(keys)
        missing = [i for i, k in enumerate(keys) if k not in cached]
        self.stats["embed_cache_hits"] += len(texts) - len(missing)

        config = types.EmbedContentConfig(task_type=task_type, output_dimensionality=self.embedding_dim)
        fresh: dict[str, list[float]] = {}
        for i in range(0, len(missing), EMBED_BATCH_SIZE):
            idx = missing[i:i + EMBED_BATCH_SIZE]
            batch = [texts[j] for j in idx]
            response, _ = self._with_retry(
                lambda _m: self._embed_client.models.embed_content(model=self.embedding_model,
                                                                    contents=batch, config=config),
                attempts=attempts, label="embedding")
            for j, e in zip(idx, response.embeddings):
                fresh[keys[j]] = l2_normalize(list(e.values))
            self.stats["embed_api_texts"] += len(batch)
            self._cache.put_many({k: fresh[k] for k in (keys[j] for j in idx)})

        return [cached.get(k) or fresh[k] for k in keys]

    @lru_cache(maxsize=4096)
    def embed_query(self, text: str) -> tuple[float, ...]:
        """Aynı sorgu tekrar gelirse API'ye gidilmez (değerlendirmede her soru 3 modda aranır)."""
        # Kullanıcı bekliyor: en fazla 3 deneme (~1 dk), sonra hata. Toplu yüklemede 6 deneme.
        return tuple(self.embed([text], "RETRIEVAL_QUERY", attempts=3)[0])


@lru_cache
def get_gemini() -> GeminiClient:
    return GeminiClient()
