"""LegalRulePack şeması.

Prompt'un 6. bölümü her kuralda kaynak, tarih, sürüm, kanıt gereksinimi ve
insan onayı zorunlu kılar. Şema bunu TİP düzeyinde zorlar: kaynağı olmayan
kural yüklenemez.
"""
from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Durum(StrEnum):
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    RETIRED = "RETIRED"


class Siddet(StrEnum):
    BILGI = "INFO"
    DUSUK = "LOW"
    ORTA = "MEDIUM"
    YUKSEK = "HIGH"
    KRITIK = "CRITICAL"


class Sonuc(StrEnum):
    """Kural değerlendirme sonucu.

    UNKNOWN ayrı bir değerdir ve ASLA COMPLIANT sayılmaz — prompt'un
    değişmez ilkesi.
    """

    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"
    UNKNOWN = "UNKNOWN"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"


class Kaynak(BaseModel):
    """Resmî kaynak. Uydurulamaz; doğrulanmamışsa `dogrulandi=False` kalır."""

    model_config = ConfigDict(extra="forbid")

    url: HttpUrl
    otorite: str
    madde: str = ""
    yayim_tarihi: date | None = None
    yururluk_tarihi: date | None = None
    alinma_tarihi: date | None = None
    icerik_ozeti: str = ""          # kaynağın alındığı andaki SHA-256
    dogrulandi: bool = False        # insan tarafından kaynağa bakılarak teyit edildi mi


class Kural(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    baslik_tr: str
    baslik_en: str
    aciklama_tr: str = ""
    aciklama_en: str = ""
    kaynaklar: list[Kaynak] = Field(min_length=1)
    uygulanabilirlik: dict[str, object] = Field(default_factory=dict)
    istisnalar: list[str] = Field(default_factory=list)
    kanit_gereksinimi: list[str] = Field(min_length=1)
    siddet: Siddet = Siddet.ORTA
    guven: float = Field(default=0.5, ge=0.0, le=1.0)
    insan_incelemesi: bool = True


class KuralPaketiIcerik(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kod: str
    surum: str
    jurisdiction: str
    regulation_code: str
    baslik_tr: str
    baslik_en: str
    durum: Durum = Durum.DRAFT
    onaylayan: str | None = None
    onay_zamani: str | None = None
    notlar: str = ""
    kurallar: list[Kural] = Field(min_length=1)
