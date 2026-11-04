"""Değerlendirme ve uçtan uca testler için Keycloak'tan demo kullanıcı token'ı alır (yalnızca yerel geliştirme).
Password grant yalnızca geliştirme içindir; arayüz gerçek girişte PKCE kullanır."""
from __future__ import annotations

import os
from functools import lru_cache

import httpx

from common.config import get_settings

# Windows'ta "localhost" önce IPv6 (::1) dener; Docker'daki Keycloak'a IPv6 bağlantısı ~20 sn bekletiyor.
# Adresi değiştirmek token'daki issuer'ı değiştirir (API reddeder), bu yüzden yalnızca IPv4 zorlanır.


@lru_cache(maxsize=16)
def token_for(username: str) -> str:
    get_settings()  # .env yüklensin
    url = f"{os.getenv('KEYCLOAK_URL', 'http://localhost:8081')}/realms/{os.getenv('KEYCLOAK_REALM', 'isbilir')}" \
          "/protocol/openid-connect/token"
    with httpx.Client(transport=httpx.HTTPTransport(local_address="0.0.0.0"), timeout=20) as client:
        r = client.post(url, data={"grant_type": "password", "client_id": "isbilir-web", "username": username,
                                    "password": os.environ["KEYCLOAK_DEMO_PASSWORD"]})
    r.raise_for_status()
    return r.json()["access_token"]


def api(username: str, base_url: str | None = None, timeout: float = 150) -> httpx.Client:
    base = base_url or os.getenv("E2E_API_URL") or get_settings().backend_api_url
    return httpx.Client(base_url=base, headers={"Authorization": f"Bearer {token_for(username)}"}, timeout=timeout,
                        transport=httpx.HTTPTransport(local_address="0.0.0.0"))
