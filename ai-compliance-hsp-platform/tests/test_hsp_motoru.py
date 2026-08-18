"""HSP karar motoru: varsayilan DENY, fail-open yok."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from acp_hsp.hrpl import HrplKurali, HrplPolitikasi, Kosul
from acp_hsp.manifest import BeyanEdilenEylem, MakinePasaportu
from acp_hsp.motor import BelirtecDeposu, EylemIstegi, karar_ver
from acp_hsp.taksonomi import Alan, Duyarlilik, Karar


def pasaport(*eylemler: tuple[str, Alan]) -> MakinePasaportu:
    return MakinePasaportu(
        makine_id="m1", ad="Test Ajani", operator="acme",
        eylemler=[
            BeyanEdilenEylem(ad=ad, alan=alan, amac="test") for ad, alan in eylemler
        ],
    )


def politika(*kurallar: HrplKurali, varsayilan: Karar = Karar.DENY) -> HrplPolitikasi:
    return HrplPolitikasi(
        id="p1", surum="1.0.0", ozne_id="ozne-1",
        varsayilan=varsayilan, kurallar=list(kurallar),
    )


def istek(**kw) -> EylemIstegi:
    veri = {
        "makine_id": "m1", "ozne_id": "ozne-1", "alan": Alan.KNOW,
        "eylem": "profil_oku",
    }
    veri.update(kw)
    return EylemIstegi(**veri)


def test_politika_yoksa_reddedilir():
    """Fail-closed: politika bulunamazsa izin verilmez."""
    k = karar_ver(istek(), None, pasaport(("profil_oku", Alan.KNOW)))
    assert k.karar is Karar.DENY
    assert "fail-closed" in " ".join(k.gerekce)


def test_pasaport_yoksa_reddedilir():
    k = karar_ver(istek(), politika(), None)
    assert k.karar is Karar.DENY


def test_beyan_edilmemis_eylem_reddedilir():
    p = politika(HrplKurali(id="r1", alan=Alan.KNOW, eylemler=["*"], etki=Karar.ALLOW))
    k = karar_ver(istek(eylem="gizli_okuma"), p, pasaport(("profil_oku", Alan.KNOW)))
    assert k.karar is Karar.DENY
    assert "beyan edilmemis" in " ".join(k.gerekce)


def test_bos_politika_varsayilan_deny():
    k = karar_ver(istek(), politika(), pasaport(("profil_oku", Alan.KNOW)))
    assert k.karar is Karar.DENY


def test_acik_izin_calisir():
    p = politika(HrplKurali(id="r1", alan=Alan.KNOW, eylemler=["profil_oku"], etki=Karar.ALLOW))
    k = karar_ver(istek(), p, pasaport(("profil_oku", Alan.KNOW)))
    assert k.karar is Karar.ALLOW
    assert k.kural_id == "r1"


def test_yasak_izni_golgeler():
    p = politika(
        HrplKurali(id="izin", alan=Alan.KNOW, eylemler=["*"], etki=Karar.ALLOW),
        HrplKurali(id="yasak", alan=Alan.KNOW, eylemler=["profil_oku"], etki=Karar.DENY),
    )
    k = karar_ver(istek(), p, pasaport(("profil_oku", Alan.KNOW)))
    assert k.karar is Karar.DENY
    assert k.kural_id == "yasak"


def test_know_izni_act_yetkisi_vermez():
    """HSP'nin ana ayrimi: ogrenme yetkisi eylem yetkisi degildir."""
    p = politika(HrplKurali(id="r1", alan=Alan.KNOW, eylemler=["*"], etki=Karar.ALLOW))
    pas = pasaport(("profil_oku", Alan.KNOW), ("hesap_kapat", Alan.ACT))
    k = karar_ver(istek(alan=Alan.ACT, eylem="hesap_kapat"), p, pas)
    assert k.karar is Karar.DENY


@pytest.mark.parametrize("eylem", ["para_transferi", "fiziksel_temas", "noro_uyarim"])
def test_geri_alinamaz_eylem_insan_onayi_ister(eylem):
    p = politika(HrplKurali(id="r1", alan=Alan.ACT, eylemler=["*"], etki=Karar.ALLOW))
    k = karar_ver(
        istek(alan=Alan.ACT, eylem=eylem), p, pasaport((eylem, Alan.ACT))
    )
    assert k.karar is Karar.REVIEW


def test_insan_onayi_varsa_geri_alinamaz_eylem_gecebilir():
    p = politika(HrplKurali(id="r1", alan=Alan.ACT, eylemler=["*"], etki=Karar.ALLOW))
    k = karar_ver(
        istek(alan=Alan.ACT, eylem="para_transferi", insan_onayi_var=True),
        p, pasaport(("para_transferi", Alan.ACT)),
    )
    assert k.karar is Karar.ALLOW


def test_duyarlilik_tavani_asilirsa_izin_dusmez():
    p = politika(
        HrplKurali(
            id="r1", alan=Alan.KNOW, eylemler=["profil_oku"], etki=Karar.ALLOW,
            kosul=Kosul(azami_duyarlilik=Duyarlilik.KISISEL),
        )
    )
    k = karar_ver(
        istek(duyarlilik=Duyarlilik.NORO), p, pasaport(("profil_oku", Alan.KNOW))
    )
    assert k.karar is Karar.DENY
    assert any("duyarlilig" in g for g in k.gerekce)


def test_amac_disi_kullanim_reddedilir():
    p = politika(
        HrplKurali(
            id="r1", alan=Alan.KNOW, eylemler=["profil_oku"], etki=Karar.ALLOW,
            kosul=Kosul(amac=["destek"]),
        )
    )
    assert karar_ver(istek(amac="pazarlama"), p, pasaport(("profil_oku", Alan.KNOW))).karar is Karar.DENY
    assert karar_ver(istek(amac="destek"), p, pasaport(("profil_oku", Alan.KNOW))).karar is Karar.ALLOW


def test_baskasinin_politikasi_kullanilamaz():
    p = HrplPolitikasi(id="p2", surum="1", ozne_id="baska-ozne")
    assert karar_ver(istek(), p, pasaport(("profil_oku", Alan.KNOW))).karar is Karar.DENY


class TestBelirtec:
    def test_tek_kullanimlik(self):
        depo = BelirtecDeposu()
        i = istek()
        b = depo.uret(i)
        assert depo.tuket(b.deger, i)[0] is True
        assert depo.tuket(b.deger, i)[0] is False

    def test_baska_eyleme_kullanilamaz(self):
        depo = BelirtecDeposu()
        b = depo.uret(istek())
        tamam, neden = depo.tuket(b.deger, istek(eylem="hesap_kapat"))
        assert tamam is False
        assert "ait degil" in neden

    def test_suresi_dolan_gecersiz(self):
        depo = BelirtecDeposu()
        b = depo.uret(istek())
        b.bitis = datetime.now(UTC) - timedelta(seconds=1)
        assert depo.tuket(b.deger, istek())[0] is False

    def test_iptal_edilen_gecersiz(self):
        depo = BelirtecDeposu()
        b = depo.uret(istek())
        assert depo.iptal_et(b.deger) is True
        assert depo.tuket(b.deger, istek())[0] is False
