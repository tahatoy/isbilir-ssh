"""Sohbet modeli soyutlaması (tool calling destekli).

Hem Gemini hem Ollama "OpenAI uyumlu" bir API sunar. Bu yüzden tek bir istemci (openai paketi) ile
ikisini de konuşabiliriz; sağlayıcı .env'deki LLM_PROVIDER ile seçilir:
    LLM_PROVIDER=gemini   -> bulut, ücretli, güçlü
    LLM_PROVIDER=ollama   -> yerel (ör. qwen3:8b), ücretsiz, veri bilgisayardan çıkmaz (KVKK)

C# karşılığı: Microsoft.Extensions.AI'daki IChatClient. .NET tarafı da aynı yaklaşımı kullanıyor.
"""
from __future__ import annotations

import json
import logging
import random
import time
from dataclasses import dataclass, field
from functools import lru_cache

from openai import OpenAI

from common.config import get_settings
from common.pricing import cost_usd

GEMINI_OPENAI_BASE = "https://generativelanguage.googleapis.com/v1beta/openai/"
log = logging.getLogger("llm")


class LlmQuotaExceeded(RuntimeError):
    """Kota/harcama limiti doldu: beklemek işe yaramaz, hemen hata verilir."""


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class ChatUsage:
    model: str
    provider: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: int = 0
    cost_usd: float = 0.0

    def add(self, other: "ChatUsage") -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.latency_ms += other.latency_ms
        self.cost_usd = round(self.cost_usd + other.cost_usd, 6)


@dataclass
class ChatResult:
    content: str
    tool_calls: list[ToolCall]
    usage: ChatUsage
    assistant_message: dict = field(default_factory=dict)   # geçmişe eklenecek ham mesaj


class ChatModel:
    def __init__(self, provider: str | None = None) -> None:
        s = get_settings()
        self.provider = provider or s.llm_provider
        if self.provider == "ollama":
            self.model = s.ollama_model
            self._client = OpenAI(base_url=f"{s.ollama_url}/v1", api_key="ollama", timeout=180, max_retries=0)
        elif self.provider == "gemini":
            self.model = s.gemini_model
            self._client = OpenAI(base_url=GEMINI_OPENAI_BASE, api_key=s.gemini_api_key, timeout=60, max_retries=0)
        else:
            raise ValueError(f"Bilinmeyen LLM_PROVIDER: {self.provider} (gemini | ollama)")

    def chat(self, messages: list[dict], tools: list[dict] | None = None, temperature: float = 0.2,
             json_mode: bool = False, attempts: int = 3) -> ChatResult:
        kwargs: dict = {"model": self.model, "messages": messages, "temperature": temperature}
        if tools:
            kwargs["tools"] = tools
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        started = time.perf_counter()
        for attempt in range(attempts):
            try:
                response = self._client.chat.completions.create(**kwargs)
                break
            except Exception as exc:
                status = getattr(exc, "status_code", None)
                text = str(exc)
                if status == 429 and ("spending cap" in text.lower() or "PerDay" in text):
                    raise LlmQuotaExceeded("LLM kotası/harcama limiti doldu: " + text[:200]) from exc
                if status in (400, 401, 403, 404) or attempt == attempts - 1:
                    body = getattr(exc, "body", None)
                    log.error("LLM isteği reddedildi (%s): %s", status, json.dumps(body, ensure_ascii=False)[:800] if body else text[:800])
                    raise
                wait = min(20, 2 * 2 ** attempt) + random.uniform(0, 1)
                log.warning("LLM denemesi %d/%d başarısız (%s). %.0f sn sonra tekrar.", attempt + 1, attempts,
                            status or type(exc).__name__, wait)
                time.sleep(wait)

        message = response.choices[0].message
        usage = response.usage
        input_tokens = getattr(usage, "prompt_tokens", 0) or 0
        output_tokens = getattr(usage, "completion_tokens", 0) or 0
        chat_usage = ChatUsage(
            model=self.model, provider=self.provider, input_tokens=input_tokens, output_tokens=output_tokens,
            latency_ms=int((time.perf_counter() - started) * 1000),
            cost_usd=cost_usd(self.model, input_tokens, output_tokens, self.provider))

        calls: list[ToolCall] = []
        for tc in message.tool_calls or []:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"_raw": tc.function.arguments}
            calls.append(ToolCall(id=tc.id or f"call_{len(calls)}", name=tc.function.name, arguments=args))

        # Araç çağrısı içeren asistan mesajında içerik boşsa None gönderilir (bazı sağlayıcılar "" kabul etmiyor).
        assistant_message: dict = {"role": "assistant", "content": message.content or None}
        if message.tool_calls:
            # Araç çağrıları modelin döndürdüğü haliyle geri gönderilir. Gemini 3, her çağrıya bir
            # "thought_signature" (extra_content alanında) ekler ve sonraki istekte bunu bekler; kendimiz
            # yeniden kurarsak bu alan kaybolur ve istek 400 ile reddedilir.
            dumped = [tc.model_dump(exclude_none=True) for tc in message.tool_calls]
            for d, c in zip(dumped, calls):
                d["id"] = c.id   # araç sonucu mesajındaki tool_call_id ile aynı olmalı
            assistant_message["tool_calls"] = dumped
        return ChatResult(content=(message.content or "").strip(), tool_calls=calls, usage=chat_usage,
                          assistant_message=assistant_message)


@lru_cache
def get_chat_model(provider: str | None = None) -> ChatModel:
    return ChatModel(provider)
