"""HTTP giriş/çıkış şemaları."""
from __future__ import annotations

from acp_hsp.taksonomi import Alan, Duyarlilik
from pydantic import BaseModel, ConfigDict, Field


class GirisIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kiraci: str
    kullanici_adi: str
    parola: str = Field(repr=False)     # log/temsilde görünmesin


class GirisYaniti(BaseModel):
    erisim_belirteci: str
    tur: str = "bearer"
    parola_degistir: bool = False
    yetkiler: list[str] = Field(default_factory=list)


class DegerlendirmeIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    paket: str
    ozellikler: dict[str, object] = Field(default_factory=dict)
    kanitlar: list[str] = Field(default_factory=list)


class DegerlendirmeSatiri(BaseModel):
    kural_id: str
    sonuc: str
    siddet: str
    eksik_kanit: list[str] = Field(default_factory=list)
    gerekce: list[str] = Field(default_factory=list)
    insan_incelemesi: bool = True


class DegerlendirmeYaniti(BaseModel):
    paket: str
    paket_surumu: str
    durum: str
    ozet: dict[str, int]
    satirlar: list[DegerlendirmeSatiri]
    uyari: str | None = None


class HspKararIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    makine_id: str
    ozne_id: str
    alan: Alan
    eylem: str
    amac: str = ""
    hukuki_dayanak: str = ""
    duyarlilik: Duyarlilik = Duyarlilik.GENEL
    geri_alinabilir: bool = True
    insan_onayi_var: bool = False


class HspKararYaniti(BaseModel):
    karar: str
    mesaj: str
    gerekce: list[str]
    politika_surumu: str
    kural_id: str | None = None
    yetenek_belirteci: str | None = None
    makbuz_id: str
    makbuz_ozeti: str
