"""Denetim günlüğü ve zincir doğrulama."""
from __future__ import annotations

import json

from acp_core.audit import zincir_dogrula
from acp_core.models import DenetimOlayi
from acp_identity import yetkiler as Y
from acp_identity.kapsam import Kimlik
from fastapi import APIRouter, Depends
from sqlalchemy import select

from ..bagimliliklar import Oturum, yetki_gerekli

yonlendirici = APIRouter(prefix="/api/v1/denetim", tags=["denetim"])


@yonlendirici.get("")
async def olaylar(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.DENETIM_OKU)),
    limit: int = 100,
) -> list[dict]:
    sonuc = await oturum.execute(
        select(DenetimOlayi)
        .where(DenetimOlayi.kiraci_id == kimlik.kiraci_id)
        .order_by(DenetimOlayi.sira.desc())
        .limit(min(limit, 500))
    )
    return [
        {
            "sira": o.sira, "zaman": o.zaman.isoformat(), "aktor": o.aktor,
            "eylem": o.eylem, "kaynak": o.kaynak, "sonuc": o.sonuc,
            "ayrinti": json.loads(o.ayrinti), "ozet": o.ozet,
        }
        for o in sonuc.scalars()
    ]


@yonlendirici.get("/dogrula")
async def dogrula(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.DENETIM_OKU)),
) -> dict:
    gecerli, sayi, bozuk = await zincir_dogrula(oturum, kimlik.kiraci_id)
    return {"gecerli": gecerli, "kontrol_edilen": sayi, "ilk_bozuk_kayit": bozuk}
