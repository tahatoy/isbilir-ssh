"""Agent araçlarının .NET API'sine erişimi.

Önemli tasarım kararı: Agent veritabanına DOĞRUDAN gitmez. Makine, servis geçmişi, parça ve onay
talepleri .NET API'si üzerinden, isteği yapan kullanıcının KENDİ token'ıyla alınır. Böylece yetki
kuralları (bayi filtresi, rol kontrolleri) tek yerde, .NET'te kalır; agent kullanıcının göremediği
bir veriyi göremez. C# karşılığı: kullanıcı token'ını taşıyan bir typed HttpClient.
"""
from __future__ import annotations

import httpx

from common.config import get_settings


class BackendError(RuntimeError):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


class BackendClient:
    def __init__(self, user_token: str) -> None:
        self._client = httpx.Client(
            base_url=get_settings().backend_api_url,
            headers={"Authorization": f"Bearer {user_token}", "Accept": "application/json"},
            timeout=20,
        )

    def close(self) -> None:
        self._client.close()

    def _get(self, path: str, params: dict | None = None):
        response = self._client.get(path, params=params)
        if response.status_code == 404:
            return None
        if response.status_code >= 400:
            raise BackendError(response.status_code, f"API {path}: {response.status_code} {response.text[:200]}")
        return response.json()

    def get_machine(self, serial_no: str):
        return self._get(f"/api/machines/{serial_no}")

    def get_service_history(self, serial_no: str, take: int = 10):
        return self._get(f"/api/machines/{serial_no}/service-history", {"take": take})

    def get_part(self, part_no: str):
        return self._get(f"/api/parts/{part_no}")

    def search_parts(self, model_code: str | None, query: str | None):
        return self._get("/api/parts", {k: v for k, v in {"modelCode": model_code, "q": query}.items() if v})

    def create_approval(self, approval_type: str, summary: str, payload: dict) -> dict:
        response = self._client.post("/api/approvals", json={
            "type": approval_type, "summary": summary, "payload": payload, "requestedVia": "Agent"})
        if response.status_code >= 400:
            raise BackendError(response.status_code, f"Onay talebi açılamadı: {response.status_code} {response.text[:200]}")
        return response.json()
