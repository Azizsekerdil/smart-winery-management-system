"""Kimlik doğrulama uç noktaları."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from acp_core.audit import denetle
from acp_core.i18n import cevir
from acp_core.models import Kiraci, Kullanici
from acp_identity.guvenlik import belirtec_uret, parola_dogrula
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from ..bagimliliklar import Dil, Oturum
from ..semalar import GirisIstegi, GirisYaniti

yonlendirici = APIRouter(prefix="/api/v1/kimlik", tags=["kimlik"])

AZAMI_DENEME = 5
KILIT_DAKIKA = 15


@yonlendirici.post("/giris", response_model=GirisYaniti)
async def giris(istek: GirisIstegi, oturum: Oturum, dil: Dil) -> GirisYaniti:
    kiraci = (
        await oturum.execute(select(Kiraci).where(Kiraci.slug == istek.kiraci))
    ).scalar_one_or_none()

    # Kiracı yoksa da kullanıcı yoksa da AYNI cevap döner: farklı mesaj,
    # hangi kiracıların var olduğunu sızdıran bir numaralandırma kanalıdır.
    kullanici = None
    if kiraci:
        kullanici = (
            await oturum.execute(
                select(Kullanici).where(
                    Kullanici.kiraci_id == kiraci.id,
                    Kullanici.kullanici_adi == istek.kullanici_adi,
                )
            )
        ).scalar_one_or_none()

    if kullanici is None or not kullanici.aktif:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, cevir("kimlik.gecersiz", dil))

    simdi = datetime.now(UTC)
    if kullanici.kilit_bitis and kullanici.kilit_bitis.replace(tzinfo=UTC) > simdi:
        await denetle(
            oturum, kiraci_id=kullanici.kiraci_id, aktor=kullanici.kullanici_adi,
            eylem="kimlik.giris", sonuc="KILITLI",
        )
        await oturum.commit()
        raise HTTPException(status.HTTP_423_LOCKED, cevir("kimlik.kilitli", dil))

    if not parola_dogrula(kullanici.parola_ozeti, istek.parola):
        kullanici.basarisiz_deneme += 1
        if kullanici.basarisiz_deneme >= AZAMI_DENEME:
            kullanici.kilit_bitis = simdi + timedelta(minutes=KILIT_DAKIKA)
            kullanici.basarisiz_deneme = 0
        await denetle(
            oturum, kiraci_id=kullanici.kiraci_id, aktor=kullanici.kullanici_adi,
            eylem="kimlik.giris", sonuc="BASARISIZ",
        )
        await oturum.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, cevir("kimlik.gecersiz", dil))

    kullanici.basarisiz_deneme = 0
    kullanici.kilit_bitis = None
    yetkiler: set[str] = set()
    for baglanti in kullanici.roller:
        yetkiler.update(y for y in baglanti.rol.yetkiler.split(",") if y)

    await denetle(
        oturum, kiraci_id=kullanici.kiraci_id, aktor=kullanici.kullanici_adi,
        eylem="kimlik.giris", sonuc="OK", ayrinti={"yetki_sayisi": len(yetkiler)},
    )
    await oturum.commit()

    return GirisYaniti(
        erisim_belirteci=belirtec_uret(kullanici.id, kullanici.kiraci_id, sorted(yetkiler)),
        parola_degistir=kullanici.parola_degistir,
        yetkiler=sorted(yetkiler),
    )
