"""Kural paketi ve HSP politika/pasaport kaydı (bellek içi kayıt defteri).

Phase 2 kapsamı: paketler dosyadan okunur, politikalar ve pasaportlar süreç
belleğinde tutulur. Phase 8 bunları kalıcı depoya ve imzalı dağıtıma taşıyacak
(IMPLEMENTATION_PLAN.md). Şu hâliyle NOT_IMPLEMENTED olan taraf açıkça budur.
"""
from __future__ import annotations

from pathlib import Path

from acp_core.config import ayarlar
from acp_hsp.hrpl import HrplPolitikasi
from acp_hsp.manifest import MakinePasaportu
from acp_hsp.motor import BelirtecDeposu
from acp_policy.semalar import KuralPaketiIcerik
from acp_policy.yukleyici import paket_ozeti, paketleri_yukle


class Kayit:
    def __init__(self) -> None:
        self.paketler: dict[str, KuralPaketiIcerik] = {}
        self.politikalar: dict[str, HrplPolitikasi] = {}
        self.pasaportlar: dict[str, MakinePasaportu] = {}
        self.belirtecler = BelirtecDeposu()

    def paketleri_yukle(self, dizin: str | Path | None = None) -> int:
        yol = Path(dizin or ayarlar().rulepack_dizini)
        if not yol.exists():
            return 0
        for paket in paketleri_yukle(yol):
            self.paketler[paket.kod] = paket
        return len(self.paketler)

    def paket_ozeti(self, kod: str) -> str | None:
        paket = self.paketler.get(kod)
        return paket_ozeti(paket) if paket else None


KAYIT = Kayit()
