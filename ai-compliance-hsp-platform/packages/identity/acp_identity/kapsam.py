"""Kiracı kapsamı ve yetki denetimi.

Neden ayrı katman: `select(Model)` çağrısını serbest bıraksaydık bir uç
noktada `kiraci_id` filtresini unutmak, başka kiracının verisini döndürmek
demek olurdu. Buradaki yardımcılar kiracıyı ZORUNLU parametre yapar.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from acp_core.errors import KiraciAyrimiIhlali, YetkiYok
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(frozen=True)
class Kimlik:
    """İstek sahibinin çözülmüş kimliği."""

    kullanici_id: str
    kullanici_adi: str
    kiraci_id: str
    yetkiler: frozenset[str] = field(default_factory=frozenset)

    def yetkili_mi(self, *gerekli: str) -> bool:
        return all(y in self.yetkiler for y in gerekli)

    def zorunlu_yetki(self, *gerekli: str) -> None:
        if not self.yetkili_mi(*gerekli):
            raise YetkiYok(", ".join(gerekli))


def kapsamli(sorgu: Select, model, kiraci_id: str) -> Select:
    """Sorguya kiracı filtresini ekler."""
    return sorgu.where(model.kiraci_id == kiraci_id)


async def kapsamli_getir(oturum: AsyncSession, model, kayit_id: str, kiraci_id: str):
    """Kaydı yalnızca kendi kiracısı içinde döndürür.

    Bulunamayan kayıt ile başka kiracının kaydı AYNI sonucu verir (None):
    farklı davranmak, kayıt kimliklerinin varlığını sızdıran bir yan kanal olurdu.
    """
    sonuc = await oturum.execute(
        kapsamli(select(model).where(model.id == kayit_id), model, kiraci_id)
    )
    return sonuc.scalar_one_or_none()


def kiraci_dogrula(kayit_kiraci_id: str, kimlik: Kimlik) -> None:
    if kayit_kiraci_id != kimlik.kiraci_id:
        raise KiraciAyrimiIhlali(kayit_kiraci_id)
