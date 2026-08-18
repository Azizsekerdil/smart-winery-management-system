"""Uctan uca: kurulum -> giris -> kural onayi -> HSP karari -> denetim zinciri."""
from __future__ import annotations

import pytest
from acp_api.baslangic import ILK_GIRIS_DOSYASI


@pytest.fixture
async def yonetici(istemci):
    """Ilk kurulum parolasiyla giris yapip belirtec dondurur."""
    assert ILK_GIRIS_DOSYASI.exists(), "ilk kurulum parola dosyasi yazilmadi"
    parola = next(
        s.split(":", 1)[1].strip()
        for s in ILK_GIRIS_DOSYASI.read_text(encoding="utf-8").splitlines()
        if s.strip().startswith("Parola")
    )
    yanit = await istemci.post(
        "/api/v1/kimlik/giris",
        json={"kiraci": "varsayilan", "kullanici_adi": "admin", "parola": parola},
    )
    assert yanit.status_code == 200, yanit.text
    return yanit.json()["erisim_belirteci"]


def basliklar(belirtec: str, dil: str = "tr") -> dict:
    return {"Authorization": f"Bearer {belirtec}", "Accept-Language": dil}


async def test_saglik(istemci):
    yanit = await istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json()["kural_paketi"] == 2


async def test_ilk_kurulum_parolasi_yanitla_donmez(istemci, yonetici):
    """Uretilen parola API yanitinda veya belirtecte gorunmemeli."""
    yanit = await istemci.get("/saglik")
    assert "parola" not in yanit.text.lower()


async def test_belirtecsiz_erisim_reddedilir(istemci):
    assert (await istemci.get("/api/v1/denetim")).status_code == 401
    assert (await istemci.post("/api/v1/hsp/karar", json={})).status_code == 401


async def test_taslak_paket_degerlendirilemez(istemci, yonetici):
    yanit = await istemci.post(
        "/api/v1/kurallar/degerlendir",
        headers=basliklar(yonetici),
        json={"paket": "kvkk", "ozellikler": {"kisisel_veri_isleniyor": True}, "kanitlar": []},
    )
    assert yanit.status_code == 409, "onaylanmamis paket degerlendirilmemeli"


async def test_onay_sonrasi_degerlendirme(istemci, yonetici):
    onay = await istemci.post("/api/v1/kurallar/kvkk/onayla", headers=basliklar(yonetici))
    assert onay.status_code == 200
    assert onay.json()["durum"] == "APPROVED"
    assert onay.json()["uyari"], "dogrulanmamis kaynaklar icin uyari bekleniyor"

    yanit = await istemci.post(
        "/api/v1/kurallar/degerlendir",
        headers=basliklar(yonetici),
        json={"paket": "kvkk", "ozellikler": {}, "kanitlar": []},
    )
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["ozet"]["COMPLIANT"] == 0
    assert govde["ozet"]["UNKNOWN"] > 0
    assert govde["uyari"]


async def test_hsp_akisi_ve_makbuz(istemci, yonetici):
    b = basliklar(yonetici)
    await istemci.put(
        "/api/v1/hsp/pasaport", headers=b,
        json={
            "makine_id": "ajan-1", "ad": "Destek Ajani", "operator": "acme",
            "eylemler": [
                {"ad": "profil_oku", "alan": "KNOW", "amac": "destek"},
                {"ad": "hesap_kapat", "alan": "ACT", "amac": "destek",
                 "geri_alinabilir": False},
            ],
        },
    )
    await istemci.put(
        "/api/v1/hsp/politika", headers=b,
        json={
            "id": "pol-1", "surum": "1.0.0", "ozne_id": "ozne-42", "varsayilan": "DENY",
            "kurallar": [
                {"id": "izin-know", "alan": "KNOW", "eylemler": ["profil_oku"],
                 "etki": "ALLOW", "kosul": {"amac": ["destek"]}},
            ],
        },
    )

    izinli = await istemci.post(
        "/api/v1/hsp/karar", headers=b,
        json={"makine_id": "ajan-1", "ozne_id": "ozne-42", "alan": "KNOW",
              "eylem": "profil_oku", "amac": "destek"},
    )
    assert izinli.status_code == 200
    assert izinli.json()["karar"] == "ALLOW"
    assert izinli.json()["yetenek_belirteci"]

    # ACT alani icin izin kurali yok -> DENY, ve makbuz yine yazilir
    reddedilen = await istemci.post(
        "/api/v1/hsp/karar", headers=b,
        json={"makine_id": "ajan-1", "ozne_id": "ozne-42", "alan": "ACT",
              "eylem": "hesap_kapat", "amac": "destek", "geri_alinabilir": False},
    )
    assert reddedilen.status_code == 200
    assert reddedilen.json()["karar"] in {"DENY", "REVIEW"}

    makbuzlar = await istemci.get("/api/v1/hsp/makbuzlar/ozne-42", headers=b)
    kayitlar = makbuzlar.json()
    assert len(kayitlar) == 2, "reddedilen karar da makbuz uretmeli"
    assert {k["karar"] for k in kayitlar} >= {"ALLOW"}
    assert all(k["ozet"] for k in kayitlar)


async def test_belirtec_tek_kullanimlik(istemci, yonetici):
    b = basliklar(yonetici)
    await istemci.put(
        "/api/v1/hsp/pasaport", headers=b,
        json={"makine_id": "ajan-2", "ad": "A2", "operator": "acme",
              "eylemler": [{"ad": "profil_oku", "alan": "KNOW", "amac": "destek"}]},
    )
    await istemci.put(
        "/api/v1/hsp/politika", headers=b,
        json={"id": "pol-2", "surum": "1", "ozne_id": "ozne-77",
              "kurallar": [{"id": "r", "alan": "KNOW", "eylemler": ["*"], "etki": "ALLOW"}]},
    )
    govde = {"makine_id": "ajan-2", "ozne_id": "ozne-77", "alan": "KNOW",
             "eylem": "profil_oku"}
    karar = (await istemci.post("/api/v1/hsp/karar", headers=b, json=govde)).json()
    belirtec = karar["yetenek_belirteci"]

    ilk = await istemci.post(
        f"/api/v1/hsp/belirtec/tuket?deger={belirtec}", headers=b, json=govde
    )
    ikinci = await istemci.post(
        f"/api/v1/hsp/belirtec/tuket?deger={belirtec}", headers=b, json=govde
    )
    assert ilk.status_code == 200
    assert ikinci.status_code == 403


async def test_denetim_zinciri_api_uzerinden_dogrulanir(istemci, yonetici):
    yanit = await istemci.get("/api/v1/denetim/dogrula", headers=basliklar(yonetici))
    assert yanit.json()["gecerli"] is True
    assert yanit.json()["kontrol_edilen"] > 0


async def test_denetimde_parola_gorunmez(istemci, yonetici):
    yanit = await istemci.get("/api/v1/denetim", headers=basliklar(yonetici))
    metin = yanit.text.lower()
    assert "parola" not in metin or "<dusuruldu>" in metin


async def test_ingilizce_mesaj(istemci, yonetici):
    b = basliklar(yonetici, "en-US,en;q=0.9")
    await istemci.put(
        "/api/v1/hsp/pasaport", headers=b,
        json={"makine_id": "ajan-3", "ad": "A3", "operator": "acme",
              "eylemler": [{"ad": "profil_oku", "alan": "KNOW", "amac": "x"}]},
    )
    yanit = await istemci.post(
        "/api/v1/hsp/karar", headers=b,
        json={"makine_id": "ajan-3", "ozne_id": "bilinmeyen-ozne", "alan": "KNOW",
              "eylem": "profil_oku"},
    )
    assert yanit.json()["karar"] == "DENY"
    assert yanit.json()["mesaj"] == "Action denied."
