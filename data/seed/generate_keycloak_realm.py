"""Görev 1.7: Keycloak realm dosyasını seed kullanıcılarından üretir.

Kullanıcılar veritabanındaki Users tablosuyla AYNI Id'lerle oluşturulur (uuid5).
Böylece Keycloak'ın verdiği token'daki "sub" değeri doğrudan Users.Id'ye karşılık gelir.

Kullanım (repo kökünden):
    src/ai-service/.venv/Scripts/python data/seed/generate_keycloak_realm.py

Çıktı: infra/keycloak/import/isbilir-realm.json (şifre içerdiği için git'e girmez).
Keycloak container'ı bu dosyayı "--import-realm" ile açılışta içeri aktarır.
Tüm kullanıcıların şifresi .env'deki KEYCLOAK_DEMO_PASSWORD'dür (yalnızca yerel geliştirme için).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from generate_master import generate

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT = REPO_ROOT / "infra" / "keycloak" / "import" / "isbilir-realm.json"

ROLE_DESCRIPTIONS = {
    "CustomerRep": "Müşteri temsilcisi",
    "FieldTechnician": "Saha teknisyeni (iç ekip)",
    "DealerTechnician": "Bayi teknisyeni: yalnızca kendi bayisinin müşterilerini görür",
    "WarrantySpecialist": "Garanti uzmanı",
    "SshManager": "Satış sonrası hizmetler yöneticisi",
    "SystemAdmin": "Sistem yöneticisi",
}


def build_realm(users: list[dict], realm: str, api_client: str, password: str) -> dict:
    return {
        "realm": realm,
        "enabled": True,
        "displayName": "İşbilir SSH",
        "accessTokenLifespan": 1800,          # 30 dk: yerel geliştirmede sık token yenilememek için
        "sslRequired": "none",                # Yalnızca yerel geliştirme
        "registrationAllowed": False,
        "roles": {"realm": [{"name": r, "description": d} for r, d in ROLE_DESCRIPTIONS.items()]},
        "clients": [
            {
                # API'nin kimliği: token'ların "aud" (audience) değeri bu client'ı gösterir.
                "clientId": api_client,
                "name": "İşbilir API",
                "enabled": True,
                "bearerOnly": True,
                "protocol": "openid-connect",
            },
            {
                # Arayüz ve geliştirme araçlarının token aldığı public client.
                "clientId": "isbilir-web",
                "name": "İşbilir Web",
                "enabled": True,
                "publicClient": True,
                "standardFlowEnabled": True,
                "directAccessGrantsEnabled": True,   # Kullanıcı adı/şifre ile token: yalnızca geliştirme
                "redirectUris": ["http://localhost:*"],
                # "+" joker portlu redirect URI'den origin türetemez; Vue (5173) için açıkça yazılır.
                "webOrigins": ["http://localhost:5173", "+"],
                "protocol": "openid-connect",
                "protocolMappers": [
                    {
                        "name": "audience-isbilir-api",
                        "protocol": "openid-connect",
                        "protocolMapper": "oidc-audience-mapper",
                        "config": {
                            "included.client.audience": api_client,
                            "access.token.claim": "true",
                            "id.token.claim": "false",
                        },
                    }
                ],
            },
        ],
        "users": [
            {
                "id": u["id"],                       # Users.Id ile aynı
                "username": u["username"],
                "enabled": True,
                "email": f"{u['username']}@isbilir.local",
                "emailVerified": True,
                "firstName": u["full_name"].split(" ", 1)[0],
                "lastName": u["full_name"].split(" ", 1)[1] if " " in u["full_name"] else "-",
                "credentials": [{"type": "password", "value": password, "temporary": False}],
                "realmRoles": [u["role"]],
            }
            for u in users
        ],
    }


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")
    password = os.getenv("KEYCLOAK_DEMO_PASSWORD")
    if not password:
        print("HATA: .env dosyasında KEYCLOAK_DEMO_PASSWORD tanımlı değil.")
        return 1
    realm = os.getenv("KEYCLOAK_REALM", "isbilir")
    api_client = os.getenv("KEYCLOAK_CLIENT_ID", "isbilir-api")

    users = generate()["users"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build_realm(users, realm, api_client, password), ensure_ascii=False, indent=2),
                   encoding="utf-8")
    demo = sorted(u["username"] for u in users if u["username"].startswith("demo."))
    print(f"Yazıldı: {OUT.relative_to(REPO_ROOT)} ({len(users)} kullanıcı)")
    print("Demo hesapları:", ", ".join(demo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
