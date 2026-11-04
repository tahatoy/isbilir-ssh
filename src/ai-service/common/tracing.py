"""Görev 4.5: Langfuse izleme (trace). Her agent çalıştırması bir "trace", her LLM çağrısı bir "generation",
her araç çağrısı bir "span" olarak Langfuse'a gönderilir. Rol/departman etiketleriyle maliyet ve gecikme
Langfuse panelinde kırılımlı görülür.

Langfuse v4 izleri OpenTelemetry (OTLP) ile alır. Burada OTLP/HTTP JSON doğrudan gönderilir:
  - ek bağımlılık yok, SDK sürüm farklarından etkilenmez,
  - adımlar bittikten sonra gerçek başlangıç/bitiş zamanlarıyla tek seferde gönderilir,
  - gönderim arka plan iş parçacığında: Langfuse kapalıysa istek yavaşlamaz, yalnızca bir kez uyarı loglanır,
  - Langfuse'a yalnızca MASKELİ metin gider (KVKK).
.env'de LANGFUSE_PUBLIC_KEY / SECRET_KEY / HOST yoksa ya da LANGFUSE_ENABLED=off ise izleme kapalıdır.
"""
from __future__ import annotations

import json
import logging
import os
import secrets
import threading
import time

import httpx

log = logging.getLogger("tracing")
_warned = {"done": False}


def now() -> int:
    """Zaman damgası (nanosaniye, OTLP biçimi)."""
    return time.time_ns()


def _config() -> tuple[str, str, str] | None:
    host, pk, sk = os.getenv("LANGFUSE_HOST"), os.getenv("LANGFUSE_PUBLIC_KEY"), os.getenv("LANGFUSE_SECRET_KEY")
    if os.getenv("LANGFUSE_ENABLED", "on").lower() == "off" or not (host and pk and sk):
        return None
    return host.rstrip("/"), pk, sk


def _value(v) -> dict:
    if isinstance(v, bool):
        return {"boolValue": v}
    if isinstance(v, int):
        return {"intValue": str(v)}
    if isinstance(v, float):
        return {"doubleValue": v}
    if isinstance(v, (list, tuple)):
        return {"arrayValue": {"values": [_value(x) for x in v]}}
    if not isinstance(v, str):
        v = json.dumps(v, ensure_ascii=False, default=str)
    return {"stringValue": v[:20000]}


def _attrs(d: dict) -> list[dict]:
    return [{"key": k, "value": _value(v)} for k, v in d.items() if v is not None]


class Trace:
    def __init__(self, name: str, user_id: str | None = None, metadata: dict | None = None,
                 tags: list[str] | None = None, input: object = None) -> None:
        self.enabled = _config() is not None
        self.id = secrets.token_hex(16)          # OTLP trace id: 32 hex
        self._root_id = secrets.token_hex(8)
        self._start = now()
        self._name, self._input = name, input
        # Trace düzeyindeki alanlar her span'e yazılır (Langfuse'da güvenilir filtreleme için).
        self._common = {"langfuse.trace.name": name, "langfuse.user.id": user_id,
                        "langfuse.trace.tags": [t for t in (tags or []) if t]}
        for k, v in (metadata or {}).items():
            self._common[f"langfuse.trace.metadata.{k}"] = v
        self._spans: list[dict] = []

    def _add(self, name: str, start: int, end: int, attributes: dict, parent: str | None) -> None:
        span = {"traceId": self.id, "spanId": secrets.token_hex(8) if parent else self._root_id, "name": name,
                "kind": 1, "startTimeUnixNano": str(start), "endTimeUnixNano": str(end),
                "attributes": _attrs({**self._common, **attributes})}
        if parent:
            span["parentSpanId"] = parent
        self._spans.append(span)

    def generation(self, name: str, model: str, input: object, output: object, start: int, end: int,
                   input_tokens: int, output_tokens: int, cost_usd: float, metadata: dict | None = None) -> None:
        if not self.enabled:
            return
        self._add(name, start, end, {
            "langfuse.observation.type": "generation", "langfuse.observation.model.name": model,
            "langfuse.observation.input": input, "langfuse.observation.output": output,
            "langfuse.observation.usage_details": json.dumps({"input": input_tokens, "output": output_tokens}),
            "langfuse.observation.cost_details": json.dumps({"total": cost_usd}),
            **{f"langfuse.observation.metadata.{k}": v for k, v in (metadata or {}).items()}}, self._root_id)

    def span(self, name: str, input: object, output: object, start: int, end: int, level: str = "DEFAULT") -> None:
        if not self.enabled:
            return
        self._add(name, start, end, {"langfuse.observation.type": "span", "langfuse.observation.input": input,
                                     "langfuse.observation.output": output, "langfuse.observation.level": level},
                  self._root_id)

    def finish(self, output: object = None, metadata: dict | None = None) -> None:
        cfg = _config()
        if cfg is None:
            return
        for k, v in (metadata or {}).items():
            self._common[f"langfuse.trace.metadata.{k}"] = v
        self._add(self._name, self._start, now(), {
            "langfuse.observation.type": "span", "langfuse.trace.input": self._input, "langfuse.trace.output": output,
            "langfuse.observation.input": self._input, "langfuse.observation.output": output}, None)
        payload = {"resourceSpans": [{
            "resource": {"attributes": _attrs({"service.name": "isbilir-ai-service"})},
            "scopeSpans": [{"scope": {"name": "isbilir"}, "spans": self._spans}]}]}
        threading.Thread(target=_send, args=(cfg, payload), daemon=True).start()


def _send(cfg: tuple[str, str, str], payload: dict) -> None:
    host, pk, sk = cfg
    try:
        with httpx.Client(transport=httpx.HTTPTransport(local_address="0.0.0.0"), timeout=10) as client:
            r = client.post(f"{host}/api/public/otel/v1/traces", json=payload, auth=(pk, sk),
                            headers={"x-langfuse-ingestion-version": "4"})
        if r.status_code >= 300:
            raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    except Exception as exc:  # izleme hatası asıl işi etkilemez
        if not _warned["done"]:
            log.warning("Langfuse'a gönderilemedi (izleme atlandı): %s", exc)
            _warned["done"] = True
