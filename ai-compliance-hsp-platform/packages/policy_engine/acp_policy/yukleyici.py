"""Kural paketi yükleme, özetleme ve onay durumu.

Yükleme ile ETKİNLEŞTİRME ayrıdır: dosyayı okumak paketi yürürlüğe koymaz.
Yalnızca APPROVED durumdaki ve insan onaylı paketler değerlendirilir; taslak
paketler görünür ama karar üretmez.
"""
from __future__ import annotations

import json
from pathlib import Path

from acp_core.errors import KuralPaketiGecersiz
from acp_core.hashing import sha256_nesne

from .semalar import Durum, KuralPaketiIcerik


def paketi_oku(yol: Path) -> KuralPaketiIcerik:
    try:
        ham = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as hata:
        raise KuralPaketiGecersiz(f"{yol.name}: okunamadı ({hata})") from hata
    return KuralPaketiIcerik.model_validate(ham)


def paket_ozeti(paket: KuralPaketiIcerik) -> str:
    """İçerik özeti; onay alanları HARİÇ tutulur.

    Onay bilgisi özete girseydi, aynı kuralları taşıyan bir paket onaylandığı
    anda başka bir özete sahip olur ve "içerik değişti mi" sorusu
    yanıtlanamazdı.
    """
    veri = paket.model_dump(mode="json", exclude={"durum", "onaylayan", "onay_zamani"})
    return sha256_nesne(veri)


def paketleri_yukle(dizin: Path) -> list[KuralPaketiIcerik]:
    paketler = []
    for yol in sorted(dizin.rglob("*.json")):
        paketler.append(paketi_oku(yol))
    return paketler


def etkin_paketler(paketler: list[KuralPaketiIcerik]) -> list[KuralPaketiIcerik]:
    """Değerlendirmeye girecek paketler: APPROVED + onaylayan dolu."""
    return [p for p in paketler if p.durum is Durum.APPROVED and p.onaylayan]
