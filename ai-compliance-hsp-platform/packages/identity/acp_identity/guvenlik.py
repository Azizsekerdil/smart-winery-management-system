"""Parola ve belirteç işlemleri.

Argon2id seçildi: OWASP'ın parola karması için birinci önerisi. Belirteçler
kısa ömürlü; yenileme akışı Phase 5'te iptal listesiyle birlikte gelir
(şu an NOT_IMPLEMENTED olarak işaretli).
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from acp_core.config import ayarlar
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_hasher = PasswordHasher()


def parola_ozetle(parola: str) -> str:
    return _hasher.hash(parola)


def parola_dogrula(ozet: str, parola: str) -> bool:
    try:
        _hasher.verify(ozet, parola)
        return True
    except (VerifyMismatchError, Exception):
        return False


def belirtec_uret(konu: str, kiraci_id: str, yetkiler: list[str], dakika: int | None = None) -> str:
    a = ayarlar()
    simdi = datetime.now(UTC)
    veri = {
        "sub": konu,
        "tid": kiraci_id,
        "scp": yetkiler,
        "iat": int(simdi.timestamp()),
        "exp": int((simdi + timedelta(minutes=dakika or a.erisim_belirteci_dakika)).timestamp()),
    }
    return jwt.encode(veri, a.jwt_gizli, algorithm=a.jwt_algoritma)


def belirtec_coz(belirtec: str) -> dict[str, Any]:
    a = ayarlar()
    return jwt.decode(belirtec, a.jwt_gizli, algorithms=[a.jwt_algoritma])
