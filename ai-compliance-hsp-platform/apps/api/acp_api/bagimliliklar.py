"""FastAPI bağımlılıkları: oturum, dil ve kimlik çözümleme."""
from __future__ import annotations

from typing import Annotated

import jwt
from acp_core.db import oturum
from acp_core.i18n import cevir, dil_sec
from acp_identity.guvenlik import belirtec_coz
from acp_identity.kapsam import Kimlik
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

Oturum = Annotated[AsyncSession, Depends(oturum)]


async def dil(accept_language: Annotated[str | None, Header()] = None) -> str:
    return dil_sec(accept_language)


Dil = Annotated[str, Depends(dil)]


async def kimlik(
    dil_kodu: Dil,
    authorization: Annotated[str | None, Header()] = None,
) -> Kimlik:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, cevir("kimlik.gecersiz", dil_kodu))
    try:
        veri = belirtec_coz(authorization.split(" ", 1)[1])
    except jwt.PyJWTError as hata:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, cevir("kimlik.gecersiz", dil_kodu)
        ) from hata
    return Kimlik(
        kullanici_id=veri["sub"],
        kullanici_adi=veri.get("unm", veri["sub"]),
        kiraci_id=veri["tid"],
        yetkiler=frozenset(veri.get("scp", [])),
    )


Kim = Annotated[Kimlik, Depends(kimlik)]


def yetki_gerekli(*gerekli: str):
    """Uç noktaya yetki kapısı ekler."""

    async def kontrol(k: Kim, dil_kodu: Dil) -> Kimlik:
        if not k.yetkili_mi(*gerekli):
            raise HTTPException(status.HTTP_403_FORBIDDEN, cevir("yetki.yok", dil_kodu))
        return k

    return kontrol
