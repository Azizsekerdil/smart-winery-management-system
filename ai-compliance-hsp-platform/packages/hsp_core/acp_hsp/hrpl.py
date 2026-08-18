"""Human Rights Policy Language (HRPL) — makinece uygulanabilir hak kuralları.

Politika bir "izin listesi" değildir: varsayılan DENY'dir ve bir eylem ancak
açık bir kural onu izinli kılarsa ve hiçbir yasak kural onu yakalamazsa
geçebilir. Bu, eksik politikanın sessizce açık kapı bırakmasını engeller.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from .taksonomi import Alan, Duyarlilik, Karar


class Kosul(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amac: list[str] = Field(default_factory=list)          # izinli amaçlar
    hukuki_dayanak: list[str] = Field(default_factory=list)
    azami_duyarlilik: Duyarlilik | None = None
    insan_onayi_gerekli: bool = False
    geri_alinabilir_olmali: bool = False
    azami_sure_gun: int | None = None


class HrplKurali(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    alan: Alan
    eylemler: list[str] = Field(min_length=1)              # "*" tümü demektir
    etki: Karar                                            # ALLOW / DENY / REVIEW
    kosul: Kosul = Field(default_factory=Kosul)
    aciklama_tr: str = ""
    aciklama_en: str = ""


class HrplPolitikasi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    surum: str
    ozne_id: str                                           # politikanın sahibi insan
    varsayilan: Karar = Karar.DENY                         # fail-closed
    kurallar: list[HrplKurali] = Field(default_factory=list)

    def eslesen(self, alan: Alan, eylem: str) -> list[HrplKurali]:
        return [
            k for k in self.kurallar
            if k.alan is alan and ("*" in k.eylemler or eylem in k.eylemler)
        ]
