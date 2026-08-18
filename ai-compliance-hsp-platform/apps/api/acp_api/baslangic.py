"""İlk kurulum: şema, başlangıç rolleri ve ilk yönetici.

Kurulu bir sistemde veritabanı boş gelir ve hiç kullanıcı yoksa kimse giriş
yapamaz. Bu yüzden ilk açılışta rastgele parolalı bir yönetici üretilir,
parola veri klasörüne BİR KEZ yazılır ve ilk girişte değiştirilmesi istenir.
Parola günlüğe veya API yanıtına yazılmaz.
"""
from __future__ import annotations

import secrets
import string
from pathlib import Path

from acp_core.config import KOK
from acp_core.db import Taban, motor
from acp_core.models import Kiraci, Kullanici, KullaniciRol, Rol
from acp_identity.guvenlik import parola_ozetle
from acp_identity.yetkiler import BASLANGIC_ROLLERI
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

ILK_GIRIS_DOSYASI = KOK / "data" / "ILK-GIRIS.txt"
_ALFABE = (
    "".join(c for c in string.ascii_letters if c not in "lIO")
    + "".join(c for c in string.digits if c not in "01")
    + "!@#%*+-=?"
)


def parola_uret(uzunluk: int = 20) -> str:
    while True:
        p = "".join(secrets.choice(_ALFABE) for _ in range(uzunluk))
        if (any(c.islower() for c in p) and any(c.isupper() for c in p)
                and any(c.isdigit() for c in p) and any(not c.isalnum() for c in p)):
            return p


async def semayi_olustur() -> None:
    async with motor().begin() as baglanti:
        await baglanti.run_sync(Taban.metadata.create_all)


async def rolleri_ekle(oturum: AsyncSession, kiraci_id: str) -> dict[str, Rol]:
    roller: dict[str, Rol] = {}
    for kod, tanim in BASLANGIC_ROLLERI.items():
        rol = Rol(
            kiraci_id=kiraci_id, kod=kod, ad_tr=tanim["ad_tr"], ad_en=tanim["ad_en"],
            yetkiler=",".join(tanim["yetkiler"]),
        )
        oturum.add(rol)
        roller[kod] = rol
    await oturum.flush()
    return roller


async def ilk_kurulum(oturum: AsyncSession, kiraci_slug: str = "varsayilan") -> Path | None:
    """Hiç kullanıcı yoksa kiracı, roller ve yönetici oluşturur."""
    sayi = await oturum.scalar(select(func.count()).select_from(Kullanici))
    if sayi:
        return None

    kiraci = Kiraci(ad="Varsayılan Kiracı", slug=kiraci_slug)
    oturum.add(kiraci)
    await oturum.flush()

    roller = await rolleri_ekle(oturum, kiraci.id)
    parola = parola_uret()
    yonetici = Kullanici(
        kiraci_id=kiraci.id, kullanici_adi="admin", eposta="admin@localhost",
        ad_soyad="Sistem Yöneticisi", parola_ozeti=parola_ozetle(parola),
        parola_degistir=True,
    )
    oturum.add(yonetici)
    await oturum.flush()
    oturum.add(KullaniciRol(kullanici_id=yonetici.id, rol_id=roller["sistem_yoneticisi"].id))
    await oturum.commit()

    try:
        ILK_GIRIS_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
        ILK_GIRIS_DOSYASI.write_text(
            "AI COMPLIANCE ENGINE + HSP - ILK GIRIS\n"
            "======================================\n\n"
            f"  Kiraci        : {kiraci_slug}\n"
            "  Kullanici adi : admin\n"
            f"  Parola        : {parola}\n\n"
            "Bu parola yalnizca ILK GIRIS icindir; degistirdikten sonra bu dosyayi silin.\n",
            encoding="utf-8",
        )
    except OSError:
        return None
    return ILK_GIRIS_DOSYASI
