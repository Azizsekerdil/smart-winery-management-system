"""Yapılandırma. Gizli değerler koda gömülmez, ortamdan okunur."""
from __future__ import annotations

import os
import secrets
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# packages/core/acp_core/config.py -> platform kokune 3 seviye. parents[4]
# bir ust dizindeki BASKA projeyi (D:\Wine) isaret ediyordu ve veri klasoru
# yanlis yere dusuyordu; testte kural paketi 0 gorulunce yakalandi.
KOK = Path(__file__).resolve().parents[3]


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ACP_", env_file=".env", extra="ignore")

    uygulama_adi: str = "AI Compliance Engine + HSP"
    surum: str = "0.1.0"
    ortam: str = "development"
    veritabani_url: str = f"sqlite+aiosqlite:///{(KOK / 'data' / 'acp.db').as_posix()}"

    # JWT. Üretimde ortamdan verilmezse süreç başına rastgele üretilir:
    # yeniden başlatmada oturumlar düşer ama sabit bir varsayılan anahtar
    # kaynağa girmez.
    jwt_gizli: str = ""
    jwt_algoritma: str = "HS256"
    erisim_belirteci_dakika: int = 30

    # Varsayılan dil; istek başına Accept-Language ile ezilir.
    varsayilan_dil: str = "tr"

    # Kural paketleri yalnızca APPROVED durumundayken değerlendirmeye girer.
    rulepack_dizini: str = str(KOK / "rulepacks")

    @property
    def uretim_mi(self) -> bool:
        return self.ortam.lower() in {"production", "prod", "uretim"}


@lru_cache
def ayarlar() -> Ayarlar:
    a = Ayarlar()
    if not a.jwt_gizli:
        if a.uretim_mi:
            raise RuntimeError(
                "ACP_JWT_GIZLI üretimde zorunludur; varsayılan anahtar kullanılamaz."
            )
        a.jwt_gizli = os.environ.setdefault("ACP_JWT_GIZLI", secrets.token_urlsafe(48))
    return a
