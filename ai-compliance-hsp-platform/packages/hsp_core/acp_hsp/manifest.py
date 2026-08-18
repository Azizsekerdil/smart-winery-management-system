"""Machine Action Manifest (MAM) ve Machine Passport.

Bir makine ne yapabileceğini ÖNCEDEN beyan eder. Beyan edilmemiş bir eylem
istenirse karar DENY'dir: yetki sorusunun cevabı çalışma anında genişletilemez.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from .taksonomi import Alan, Duyarlilik


class BeyanEdilenEylem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ad: str
    alan: Alan
    amac: str
    okunan_duyarlilik: Duyarlilik = Duyarlilik.GENEL
    geri_alinabilir: bool = True
    insan_gozetimi: str = "human_in_the_loop"


class MakinePasaportu(BaseModel):
    """Makinenin kimliği ve beyanı. İmza alanı Phase 8'de zorunlu olacak."""

    model_config = ConfigDict(extra="forbid")

    makine_id: str
    ad: str
    operator: str
    tur: str = "software_agent"
    surum: str = "0.1.0"
    eylemler: list[BeyanEdilenEylem] = Field(default_factory=list)
    imza: str | None = None

    def eylem_bul(self, ad: str, alan: Alan) -> BeyanEdilenEylem | None:
        for e in self.eylemler:
            if e.ad == ad and e.alan is alan:
                return e
        return None
