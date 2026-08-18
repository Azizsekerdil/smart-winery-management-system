"""Kanıt ve denetim için deterministik özetleme.

Neden ayrı modül: hem audit zinciri hem rule-pack imzası hem rights receipt
aynı kanonik serileştirmeyi kullanmak zorunda. Farklı yerlerde farklı JSON
sıralaması kullanılsaydı aynı içerik farklı hash üretir ve zincir doğrulaması
sessizce bozulurdu.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def kanonik(veri: Any) -> str:
    """Anahtar sıralı, boşluksuz, UTF-8 JSON."""
    return json.dumps(veri, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_metin(metin: str) -> str:
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()


def sha256_nesne(veri: Any) -> str:
    return sha256_metin(kanonik(veri))


def zincir_ozeti(onceki_ozet: str | None, kayit: dict[str, Any]) -> str:
    """Append-only zincir halkası: önceki özet + kaydın kendisi."""
    return sha256_metin((onceki_ozet or "GENESIS") + "|" + kanonik(kayit))
