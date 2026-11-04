"""Model fiyatları (USD / 1 milyon token) ve maliyet hesabı.

Her LLM çağrısının maliyeti hesaplanıp audit log'a yazılır; böylece "soru başına maliyet" ölçülebilir.
Fiyatlar değişebilir: .env'de LLM_PRICE_INPUT_PER_M / LLM_PRICE_OUTPUT_PER_M ile ezilebilir.
Yerel modeller (Ollama) 0 maliyetlidir.
"""
from __future__ import annotations

import os

# Kaynak: sağlayıcı fiyat sayfaları (Kasım 2026). Ön ek eşleşmesi: en uzun eşleşen kazanır.
PRICES_PER_M: dict[str, tuple[float, float]] = {
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-embedding-001": (0.15, 0.0),
}


def cost_usd(model: str, input_tokens: int, output_tokens: int, provider: str = "gemini") -> float:
    if provider == "ollama":
        return 0.0
    env_in, env_out = os.getenv("LLM_PRICE_INPUT_PER_M"), os.getenv("LLM_PRICE_OUTPUT_PER_M")
    if env_in and env_out:
        price_in, price_out = float(env_in), float(env_out)
    else:
        match = max((k for k in PRICES_PER_M if model.startswith(k)), key=len, default=None)
        price_in, price_out = PRICES_PER_M.get(match, (0.0, 0.0))
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 6)
