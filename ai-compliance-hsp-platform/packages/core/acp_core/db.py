"""Veritabanı oturumu ve deklaratif taban.

SQLite yerel geliştirme, PostgreSQL üretim içindir; kod ikisini de aynı
async arayüzle kullanır.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import UTC, datetime

from sqlalchemy import DateTime, MetaData, String
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .config import ayarlar

# Adlandırma kuralı: Alembic'in ürettiği kısıtları isimlendirebilmesi ve
# SQLite'ta batch migration yapabilmesi için gerekli.
ADLANDIRMA = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Taban(DeclarativeBase):
    metadata = MetaData(naming_convention=ADLANDIRMA)


def simdi() -> datetime:
    return datetime.now(UTC)


class ZamanDamgali:
    """Oluşturma/güncelleme zamanı. Kanıt kayıtlarında zorunlu."""

    olusturuldu: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi)
    guncellendi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=simdi, onupdate=simdi
    )


class KiraciKapsamli:
    """Kiracı kapsamlı tablolar. Sorgu katmanı bu alanı filtrelemek ZORUNDA."""

    kiraci_id: Mapped[str] = mapped_column(String(36), index=True)


_motor = None
_oturum_fabrikasi: async_sessionmaker[AsyncSession] | None = None


def motor():
    global _motor, _oturum_fabrikasi
    if _motor is None:
        _motor = create_async_engine(ayarlar().veritabani_url, future=True)
        _oturum_fabrikasi = async_sessionmaker(_motor, expire_on_commit=False)
    return _motor


def oturum_fabrikasi() -> async_sessionmaker[AsyncSession]:
    motor()
    assert _oturum_fabrikasi is not None
    return _oturum_fabrikasi


async def oturum() -> AsyncIterator[AsyncSession]:
    async with oturum_fabrikasi()() as s:
        yield s
