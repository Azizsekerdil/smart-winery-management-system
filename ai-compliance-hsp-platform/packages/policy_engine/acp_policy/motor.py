"""Kural değerlendirme motoru.

Tasarım kararı: motor hukuki sonuç ÜRETMEZ, kanıt eksiğini gösterir. Bir kural
ancak gerekli kanıtların hepsi sunulduğunda COMPLIANT olabilir; kanıt eksikse
sonuç UNKNOWN veya REVIEW_REQUIRED'dır, ALLOW değildir.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .semalar import Kural, KuralPaketiIcerik, Siddet, Sonuc


@dataclass(frozen=True)
class Degerlendirme:
    kural_id: str
    paket: str
    paket_surumu: str
    sonuc: Sonuc
    siddet: Siddet
    eksik_kanit: tuple[str, ...] = ()
    gerekce: tuple[str, ...] = ()
    insan_incelemesi: bool = True


@dataclass
class Baglam:
    """Değerlendirme bağlamı.

    `ozellikler`: işlemin bilinen nitelikleri (ör. {"yurt_disi_aktarim": True}).
    `kanitlar`: sunulan kanıt anahtarları.
    Bilinmeyen bir özellik False sayılmaz; `bilinmeyen` kümesine düşer.
    """

    ozellikler: dict[str, object] = field(default_factory=dict)
    kanitlar: set[str] = field(default_factory=set)
    bilinmeyen: set[str] = field(default_factory=set)


def _uygulanabilir_mi(kural: Kural, baglam: Baglam) -> tuple[bool | None, str]:
    """(True/False/None, gerekçe). None = belirlenemedi."""
    kosullar = kural.uygulanabilirlik or {}
    if not kosullar:
        return True, "koşulsuz uygulanır"
    for anahtar, beklenen in kosullar.items():
        if anahtar not in baglam.ozellikler:
            baglam.bilinmeyen.add(anahtar)
            return None, f"'{anahtar}' bilinmiyor"
        if baglam.ozellikler[anahtar] != beklenen:
            return False, f"'{anahtar}' != {beklenen!r}"
    return True, "tüm koşullar sağlandı"


def kurali_degerlendir(
    kural: Kural, paket: KuralPaketiIcerik, baglam: Baglam
) -> Degerlendirme:
    uygulanir, neden = _uygulanabilir_mi(kural, baglam)

    if uygulanir is False:
        return Degerlendirme(
            kural.id, paket.kod, paket.surum, Sonuc.NOT_APPLICABLE, kural.siddet,
            gerekce=(neden,), insan_incelemesi=False,
        )
    if uygulanir is None:
        return Degerlendirme(
            kural.id, paket.kod, paket.surum, Sonuc.UNKNOWN, kural.siddet,
            gerekce=(neden, "bilinmeyen otomatik olarak uyumlu sayılmaz"),
            insan_incelemesi=True,
        )

    eksik = tuple(k for k in kural.kanit_gereksinimi if k not in baglam.kanitlar)
    if eksik:
        return Degerlendirme(
            kural.id, paket.kod, paket.surum, Sonuc.NON_COMPLIANT, kural.siddet,
            eksik_kanit=eksik, gerekce=(neden, "zorunlu kanıt eksik"),
            insan_incelemesi=kural.insan_incelemesi,
        )

    # Kanıt tamam olsa bile kural insan incelemesi istiyorsa sonucu tek başına
    # COMPLIANT yapmayız: motor hukuki görüş vermez.
    if kural.insan_incelemesi:
        return Degerlendirme(
            kural.id, paket.kod, paket.surum, Sonuc.REVIEW_REQUIRED, kural.siddet,
            gerekce=(neden, "kanıt tam; uzman incelemesi bekleniyor"),
            insan_incelemesi=True,
        )
    return Degerlendirme(
        kural.id, paket.kod, paket.surum, Sonuc.COMPLIANT, kural.siddet,
        gerekce=(neden, "kanıt tam"), insan_incelemesi=False,
    )


def paketi_degerlendir(paket: KuralPaketiIcerik, baglam: Baglam) -> list[Degerlendirme]:
    return [kurali_degerlendir(k, paket, baglam) for k in paket.kurallar]


def ozet(degerlendirmeler: list[Degerlendirme]) -> dict[str, int]:
    """Sonuç dağılımı. Tek bir 'uyum puanı' ÜRETİLMEZ (prompt: gamification yok)."""
    sayac: dict[str, int] = {s.value: 0 for s in Sonuc}
    for d in degerlendirmeler:
        sayac[d.sonuc.value] += 1
    return sayac
