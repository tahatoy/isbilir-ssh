"""Ayarlar: repo kökündeki .env dosyasından okunur.

C# karşılığı: appsettings + IOptions<T>. Burada tek bir "Settings" nesnesi var ve
get_settings() onu bir kez oluşturup önbellekte tutar (singleton gibi).
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[3]
DOCS_ROOT = REPO_ROOT / "data" / "docs"
EVAL_ROOT = REPO_ROOT / "eval"


@dataclass(frozen=True)
class Settings:
    sql_connection_string: str
    gemini_api_key: str
    gemini_model: str
    gemini_fallback_model: str | None
    embedding_model: str
    embedding_dim: int
    internal_api_key: str | None
    # Sohbet/agent modeli: "gemini" (bulut) ya da "ollama" (yerel, ücretsiz, veri dışarı çıkmaz)
    llm_provider: str
    ollama_url: str
    ollama_model: str
    backend_api_url: str


@lru_cache
def get_settings() -> Settings:
    load_dotenv(REPO_ROOT / ".env")
    # Uyarılar (yeniden deneme, düşülen yöntemler) terminalde görünsün. Root logger'da zaten bir
    # handler varsa (uvicorn vb.) basicConfig hiçbir şey yapmaz.
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    for noisy in ("google_genai.models", "httpx"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    def required(name: str) -> str:
        value = os.getenv(name)
        if not value:
            raise RuntimeError(f".env dosyasında {name} tanımlı değil.")
        return value

    return Settings(
        sql_connection_string=required("MSSQL_ODBC_CONNECTION_STRING"),
        gemini_api_key=required("GEMINI_API_KEY"),
        gemini_model=os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite",
        gemini_fallback_model=os.getenv("GEMINI_FALLBACK_MODEL") or None,
        embedding_model=os.getenv("GEMINI_EMBEDDING_MODEL") or "gemini-embedding-001",
        embedding_dim=int(os.getenv("EMBEDDING_DIM") or 768),
        internal_api_key=os.getenv("AI_SERVICE_INTERNAL_KEY") or None,
        llm_provider=(os.getenv("LLM_PROVIDER") or "gemini").lower(),
        ollama_url=(os.getenv("OLLAMA_URL") or "http://localhost:11434").rstrip("/"),
        ollama_model=os.getenv("OLLAMA_MODEL") or "qwen3:8b",
        backend_api_url=(os.getenv("BACKEND_API_URL") or "http://localhost:5080").rstrip("/"),
    )
