"""Ortak çekirdek alan modeli (Phase 1-2 kapsamı).

Prompt'un 7. bölümündeki varlık listesi tam kapsamda ~60 tablodur; burada
Phase 0-2 dikey diliminin GERÇEKTEN kullandığı varlıklar tanımlıdır. Kalanlar
IMPLEMENTATION_PLAN.md'de faz faz işaretlidir — tanımlanıp kullanılmayan tablo
üretmek "tamamlandı" izlenimi verirdi.

Kural: kiracı kapsamlı her tabloda `kiraci_id` zorunludur ve sorgu katmanı
(acp_identity.kapsam) bu alanı filtrelemeden veri döndürmez.
"""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import KiraciKapsamli, Taban, ZamanDamgali


def yeni_id() -> str:
    return str(uuid.uuid4())


class Kiraci(Taban, ZamanDamgali):
    """Tenant. Tüm veri izolasyonunun kökü."""

    __tablename__ = "kiraci"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    ad: Mapped[str] = mapped_column(String(200))
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    aktif: Mapped[bool] = mapped_column(Boolean, default=True)


class Kullanici(Taban, ZamanDamgali, KiraciKapsamli):
    __tablename__ = "kullanici"
    __table_args__ = (UniqueConstraint("kiraci_id", "kullanici_adi"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kullanici_adi: Mapped[str] = mapped_column(String(80), index=True)
    eposta: Mapped[str] = mapped_column(String(200))
    ad_soyad: Mapped[str] = mapped_column(String(200), default="")
    parola_ozeti: Mapped[str] = mapped_column(String(255))
    aktif: Mapped[bool] = mapped_column(Boolean, default=True)
    parola_degistir: Mapped[bool] = mapped_column(Boolean, default=True)
    basarisiz_deneme: Mapped[int] = mapped_column(Integer, default=0)
    kilit_bitis: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    roller: Mapped[list[KullaniciRol]] = relationship(
        back_populates="kullanici", cascade="all, delete-orphan", lazy="selectin"
    )


class Rol(Taban, ZamanDamgali, KiraciKapsamli):
    """Rol. Yetkiler koda gömülü değil; rol-yetki eşlemesi veridedir."""

    __tablename__ = "rol"
    __table_args__ = (UniqueConstraint("kiraci_id", "kod"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kod: Mapped[str] = mapped_column(String(60), index=True)
    ad_tr: Mapped[str] = mapped_column(String(120))
    ad_en: Mapped[str] = mapped_column(String(120))
    yetkiler: Mapped[str] = mapped_column(Text, default="")   # virgülle ayrık yetki kodları


class KullaniciRol(Taban, ZamanDamgali):
    __tablename__ = "kullanici_rol"
    __table_args__ = (UniqueConstraint("kullanici_id", "rol_id"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kullanici_id: Mapped[str] = mapped_column(ForeignKey("kullanici.id", ondelete="CASCADE"))
    rol_id: Mapped[str] = mapped_column(ForeignKey("rol.id", ondelete="CASCADE"))

    kullanici: Mapped[Kullanici] = relationship(back_populates="roller")
    rol: Mapped[Rol] = relationship(lazy="selectin")


class DenetimOlayi(Taban):
    """Append-only, hash zincirli denetim kaydı.

    `onceki_ozet` + kayıt gövdesi zincirlenir; bir satır sonradan
    değiştirilirse sonraki tüm halkaların doğrulaması bozulur. Kayıt silme ve
    güncelleme uygulama katmanında yoktur (yalnızca INSERT).
    """

    __tablename__ = "denetim_olayi"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kiraci_id: Mapped[str] = mapped_column(String(36), index=True)
    sira: Mapped[int] = mapped_column(Integer, index=True)
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    aktor: Mapped[str] = mapped_column(String(120))          # kullanıcı, servis veya "sistem"
    eylem: Mapped[str] = mapped_column(String(120), index=True)
    kaynak: Mapped[str] = mapped_column(String(200), default="")
    sonuc: Mapped[str] = mapped_column(String(40), default="OK")
    ayrinti: Mapped[str] = mapped_column(Text, default="{}")  # PII/secret İÇERMEZ
    onceki_ozet: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ozet: Mapped[str] = mapped_column(String(64), unique=True)


class KuralPaketi(Taban, ZamanDamgali):
    """Sürümlü hukuki kural paketi (LegalRulePack) kaydı.

    Paket içeriği dosyadan gelir; burada sürüm, kaynak özeti, durum ve insan
    onayı tutulur. Yalnızca APPROVED paketler değerlendirmeye girer.
    """

    __tablename__ = "kural_paketi"
    __table_args__ = (UniqueConstraint("kod", "surum"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kod: Mapped[str] = mapped_column(String(60), index=True)     # kvkk, gdpr …
    surum: Mapped[str] = mapped_column(String(30))
    jurisdiction: Mapped[str] = mapped_column(String(40))
    durum: Mapped[str] = mapped_column(String(20), default="DRAFT")  # DRAFT/APPROVED/RETIRED
    icerik_ozeti: Mapped[str] = mapped_column(String(64))
    kural_sayisi: Mapped[int] = mapped_column(Integer, default=0)
    onaylayan: Mapped[str | None] = mapped_column(String(120), nullable=True)
    onay_zamani: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class HakMakbuzu(Taban):
    """Rights Receipt — HSP kararının insan tarafından doğrulanabilir kanıtı.

    Denetim olayından ayrıdır: denetim operatöre, makbuz VERİ SAHİBİNE aittir
    ve kararın gerekçesini taşır.
    """

    __tablename__ = "hak_makbuzu"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=yeni_id)
    kiraci_id: Mapped[str] = mapped_column(String(36), index=True)
    sira: Mapped[int] = mapped_column(Integer, index=True)
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ozne_id: Mapped[str] = mapped_column(String(120), index=True)   # insan (pseudonim)
    makine_id: Mapped[str] = mapped_column(String(120), index=True)
    alan: Mapped[str] = mapped_column(String(10))                   # KNOW / DECIDE / ACT
    eylem: Mapped[str] = mapped_column(String(120))
    karar: Mapped[str] = mapped_column(String(20), index=True)      # ALLOW/DENY/REVIEW
    gerekce: Mapped[str] = mapped_column(Text, default="[]")
    politika_surumu: Mapped[str] = mapped_column(String(40), default="")
    onceki_ozet: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ozet: Mapped[str] = mapped_column(String(64), unique=True)
