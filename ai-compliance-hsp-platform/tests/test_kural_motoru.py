"""Kural motoru: bilinmeyen ve kanıt eksiği ASLA uyumlu sayılmaz."""
from __future__ import annotations

from pathlib import Path

import pytest
from acp_policy.motor import Baglam, kurali_degerlendir, ozet, paketi_degerlendir
from acp_policy.semalar import Durum, Sonuc
from acp_policy.yukleyici import etkin_paketler, paket_ozeti, paketleri_yukle

RULEPACK = Path(__file__).resolve().parents[1] / "rulepacks"


@pytest.fixture
def paketler():
    return paketleri_yukle(RULEPACK)


def test_paketler_semaya_uyuyor(paketler):
    assert {p.kod for p in paketler} == {"kvkk", "gdpr"}
    for p in paketler:
        assert p.kurallar
        for kural in p.kurallar:
            assert kural.kaynaklar, f"{kural.id}: kaynaksız kural olamaz"
            assert kural.kanit_gereksinimi, f"{kural.id}: kanıt gereksinimi boş"


def test_paketler_varsayilan_olarak_taslak(paketler):
    """Yüklenen paket kendiliğinden yürürlüğe girmez."""
    assert all(p.durum is Durum.DRAFT for p in paketler)
    assert etkin_paketler(paketler) == []


def test_ozet_onay_alanlarindan_etkilenmez(paketler):
    paket = paketler[0]
    once = paket_ozeti(paket)
    paket.durum = Durum.APPROVED
    paket.onaylayan = "uzman"
    assert paket_ozeti(paket) == once


def test_bilinmeyen_ozellik_unknown_uretir(paketler):
    kvkk = next(p for p in paketler if p.kod == "kvkk")
    baglam = Baglam(ozellikler={}, kanitlar=set())
    sonuclar = paketi_degerlendir(kvkk, baglam)
    assert all(d.sonuc is Sonuc.UNKNOWN for d in sonuclar)
    assert ozet(sonuclar)["COMPLIANT"] == 0
    assert baglam.bilinmeyen


def test_kanit_eksigi_non_compliant(paketler):
    kvkk = next(p for p in paketler if p.kod == "kvkk")
    kural = next(k for k in kvkk.kurallar if k.id == "kvkk.m10.aydinlatma")
    d = kurali_degerlendir(
        kural, kvkk, Baglam(ozellikler={"kisisel_veri_isleniyor": True}, kanitlar=set())
    )
    assert d.sonuc is Sonuc.NON_COMPLIANT
    assert set(d.eksik_kanit) == set(kural.kanit_gereksinimi)


def test_kanit_tam_ise_inceleme_bekler(paketler):
    """Kanıt tam olsa bile motor hukuki görüş vermez."""
    kvkk = next(p for p in paketler if p.kod == "kvkk")
    kural = next(k for k in kvkk.kurallar if k.id == "kvkk.m10.aydinlatma")
    d = kurali_degerlendir(
        kural, kvkk,
        Baglam(
            ozellikler={"kisisel_veri_isleniyor": True},
            kanitlar=set(kural.kanit_gereksinimi),
        ),
    )
    assert d.sonuc is Sonuc.REVIEW_REQUIRED
    assert d.insan_incelemesi is True


def test_uygulanamaz_kural_ayrilir(paketler):
    kvkk = next(p for p in paketler if p.kod == "kvkk")
    kural = next(k for k in kvkk.kurallar if k.id == "kvkk.m9.yurt_disi_aktarim")
    d = kurali_degerlendir(kural, kvkk, Baglam(ozellikler={"yurt_disi_aktarim": False}))
    assert d.sonuc is Sonuc.NOT_APPLICABLE


def test_tek_uyum_puani_uretilmez(paketler):
    """Prompt: insan hakları/uyum tek gamification skoruna indirgenmez."""
    kvkk = next(p for p in paketler if p.kod == "kvkk")
    o = ozet(paketi_degerlendir(kvkk, Baglam()))
    assert set(o) == {s.value for s in Sonuc}
    assert not any(isinstance(v, float) for v in o.values())
