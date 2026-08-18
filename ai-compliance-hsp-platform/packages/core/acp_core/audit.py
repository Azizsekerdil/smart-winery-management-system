"""Kurcalamaya dirençli denetim günlüğü ve hak makbuzu zinciri.

Zincir kiracı başınadır: bir kiracının kayıt akışı diğerininkini etkilemez ve
tek kiracının zinciri doğrulanırken diğerinin verisi okunmaz.
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .db import simdi
from .hashing import zincir_ozeti
from .models import DenetimOlayi, HakMakbuzu

# Günlüğe asla girmemesi gereken alan adları. Değer maskelenmez, alan tamamen
# düşürülür: maskelenmiş bir parola bile uzunluk bilgisi sızdırır.
YASAKLI_ALANLAR = {
    "parola", "password", "sifre", "secret", "token", "api_key", "apikey",
    "authorization", "cookie", "parola_ozeti", "private_key",
}


def temizle(ayrinti: dict[str, Any]) -> dict[str, Any]:
    """Gizli alanları düşürür, iç içe sözlüklerde de çalışır."""
    temiz: dict[str, Any] = {}
    for k, v in ayrinti.items():
        if k.lower() in YASAKLI_ALANLAR:
            temiz[k] = "<dusuruldu>"
        elif isinstance(v, dict):
            temiz[k] = temizle(v)
        else:
            temiz[k] = v
    return temiz


def zaman_metni(an: datetime) -> str:
    """Zincire giren kanonik zaman biçimi.

    SQLite saat dilimini SAKLAMAZ: kayıt yazılırken tz-aware olan değer geri
    okunduğunda naive döner ve `isoformat()` farklı bir metin üretir. Bu fark
    özeti bozar (ölçüldü: yeni yazılmış zincir doğrulamada geçersiz çıktı).
    Bu yüzden zaman her iki yönde de UTC olarak normalleştirilir.
    """
    if an.tzinfo is None:
        an = an.replace(tzinfo=UTC)
    return an.astimezone(UTC).isoformat()


async def _son(oturum: AsyncSession, model, kiraci_id: str):
    sonuc = await oturum.execute(
        select(model).where(model.kiraci_id == kiraci_id).order_by(model.sira.desc()).limit(1)
    )
    return sonuc.scalar_one_or_none()


async def denetle(
    oturum: AsyncSession,
    *,
    kiraci_id: str,
    aktor: str,
    eylem: str,
    kaynak: str = "",
    sonuc: str = "OK",
    ayrinti: dict[str, Any] | None = None,
) -> DenetimOlayi:
    """Denetim olayını zincire ekler. Yalnızca INSERT; güncelleme yolu yoktur."""
    son = await _son(oturum, DenetimOlayi, kiraci_id)
    an = simdi()
    govde = {
        "kiraci_id": kiraci_id,
        "sira": (son.sira + 1) if son else 1,
        "zaman": zaman_metni(an),
        "aktor": aktor,
        "eylem": eylem,
        "kaynak": kaynak,
        "sonuc": sonuc,
        "ayrinti": temizle(ayrinti or {}),
    }
    olay = DenetimOlayi(
        kiraci_id=kiraci_id,
        sira=govde["sira"],
        zaman=an,
        aktor=aktor,
        eylem=eylem,
        kaynak=kaynak,
        sonuc=sonuc,
        ayrinti=json.dumps(govde["ayrinti"], ensure_ascii=False),
        onceki_ozet=son.ozet if son else None,
        ozet=zincir_ozeti(son.ozet if son else None, govde),
    )
    oturum.add(olay)
    await oturum.flush()
    return olay


async def makbuz_yaz(
    oturum: AsyncSession,
    *,
    kiraci_id: str,
    ozne_id: str,
    makine_id: str,
    alan: str,
    eylem: str,
    karar: str,
    gerekce: list[str],
    politika_surumu: str,
) -> HakMakbuzu:
    son = await _son(oturum, HakMakbuzu, kiraci_id)
    an = simdi()
    govde = {
        "kiraci_id": kiraci_id,
        "sira": (son.sira + 1) if son else 1,
        "zaman": zaman_metni(an),
        "ozne_id": ozne_id,
        "makine_id": makine_id,
        "alan": alan,
        "eylem": eylem,
        "karar": karar,
        "gerekce": gerekce,
        "politika_surumu": politika_surumu,
    }
    makbuz = HakMakbuzu(
        kiraci_id=kiraci_id,
        sira=govde["sira"],
        zaman=an,
        ozne_id=ozne_id,
        makine_id=makine_id,
        alan=alan,
        eylem=eylem,
        karar=karar,
        gerekce=json.dumps(gerekce, ensure_ascii=False),
        politika_surumu=politika_surumu,
        onceki_ozet=son.ozet if son else None,
        ozet=zincir_ozeti(son.ozet if son else None, govde),
    )
    oturum.add(makbuz)
    await oturum.flush()
    return makbuz


async def zincir_dogrula(oturum: AsyncSession, kiraci_id: str) -> tuple[bool, int, str | None]:
    """(gecerli_mi, kontrol_edilen, ilk_bozuk_id) döner.

    Halkaları yeniden hesaplar; kayıt sonradan değiştirilmişse özet tutmaz.
    """
    sonuc = await oturum.execute(
        select(DenetimOlayi).where(DenetimOlayi.kiraci_id == kiraci_id).order_by(DenetimOlayi.sira)
    )
    onceki: str | None = None
    sayi = 0
    for olay in sonuc.scalars():
        govde = {
            "kiraci_id": olay.kiraci_id,
            "sira": olay.sira,
            "zaman": zaman_metni(olay.zaman),
            "aktor": olay.aktor,
            "eylem": olay.eylem,
            "kaynak": olay.kaynak,
            "sonuc": olay.sonuc,
            "ayrinti": json.loads(olay.ayrinti),
        }
        if olay.onceki_ozet != onceki or olay.ozet != zincir_ozeti(onceki, govde):
            return False, sayi, olay.id
        onceki = olay.ozet
        sayi += 1
    return True, sayi, None


async def olay_sayisi(oturum: AsyncSession, kiraci_id: str) -> int:
    return int(
        await oturum.scalar(
            select(func.count()).select_from(DenetimOlayi).where(
                DenetimOlayi.kiraci_id == kiraci_id
            )
        )
        or 0
    )
