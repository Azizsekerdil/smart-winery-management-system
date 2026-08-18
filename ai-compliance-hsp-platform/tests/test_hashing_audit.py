"""Denetim zinciri: append-only ve kurcalamaya dirençli olmalı."""
from __future__ import annotations

import pytest
from acp_core.audit import denetle, temizle, zincir_dogrula


async def test_zincir_dogrulanir(oturum):
    for i in range(5):
        await denetle(oturum, kiraci_id="t1", aktor="admin", eylem=f"olay.{i}")
    await oturum.commit()

    gecerli, sayi, bozuk = await zincir_dogrula(oturum, "t1")
    assert gecerli is True
    assert sayi == 5
    assert bozuk is None


async def test_kayit_degistirilirse_zincir_bozulur(oturum):
    olaylar = [
        await denetle(oturum, kiraci_id="t2", aktor="admin", eylem=f"olay.{i}")
        for i in range(3)
    ]
    await oturum.commit()

    # Doğrudan veritabanında oynama: uygulama katmanında güncelleme yolu yok,
    # ama saldırgan DB'ye erişirse zincir bunu YAKALAMALI.
    olaylar[1].eylem = "degistirildi"
    await oturum.commit()

    gecerli, _, bozuk = await zincir_dogrula(oturum, "t2")
    assert gecerli is False
    assert bozuk == olaylar[1].id


async def test_kiracilarin_zincirleri_bagimsiz(oturum):
    await denetle(oturum, kiraci_id="a", aktor="x", eylem="e1")
    await denetle(oturum, kiraci_id="b", aktor="y", eylem="e1")
    await denetle(oturum, kiraci_id="a", aktor="x", eylem="e2")
    await oturum.commit()

    assert (await zincir_dogrula(oturum, "a"))[1] == 2
    assert (await zincir_dogrula(oturum, "b"))[1] == 1


@pytest.mark.parametrize(
    "alan", ["parola", "password", "api_key", "token", "authorization", "parola_ozeti"]
)
def test_gizli_alanlar_dusurulur(alan):
    temiz = temizle({alan: "cok-gizli-deger", "normal": "gorunur"})
    assert "cok-gizli-deger" not in str(temiz)
    assert temiz["normal"] == "gorunur"


def test_ic_ice_gizli_alan_dusurulur():
    temiz = temizle({"ayar": {"api_key": "sk-123", "url": "https://x"}})
    assert "sk-123" not in str(temiz)
    assert temiz["ayar"]["url"] == "https://x"
