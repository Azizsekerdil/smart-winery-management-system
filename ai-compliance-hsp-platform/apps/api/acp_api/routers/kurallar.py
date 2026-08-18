"""Kural paketi listeleme, onaylama ve değerlendirme."""
from __future__ import annotations

from datetime import UTC, datetime

from acp_core.audit import denetle
from acp_identity import yetkiler as Y
from acp_identity.kapsam import Kimlik
from acp_policy.motor import Baglam, ozet, paketi_degerlendir
from acp_policy.semalar import Durum
from acp_policy.yukleyici import paket_ozeti
from fastapi import APIRouter, Depends, HTTPException, status

from ..bagimliliklar import Dil, Oturum, yetki_gerekli
from ..kayit import KAYIT
from ..semalar import DegerlendirmeIstegi, DegerlendirmeSatiri, DegerlendirmeYaniti

yonlendirici = APIRouter(prefix="/api/v1/kurallar", tags=["kurallar"])


@yonlendirici.get("", dependencies=[Depends(yetki_gerekli(Y.KURAL_OKU))])
async def paketleri_listele() -> list[dict]:
    return [
        {
            "kod": p.kod,
            "surum": p.surum,
            "jurisdiction": p.jurisdiction,
            "durum": p.durum.value,
            "kural_sayisi": len(p.kurallar),
            "icerik_ozeti": paket_ozeti(p),
            "onaylayan": p.onaylayan,
            "dogrulanmamis_kaynak": sum(
                1 for k in p.kurallar for s in k.kaynaklar if not s.dogrulandi
            ),
        }
        for p in KAYIT.paketler.values()
    ]


@yonlendirici.post("/{kod}/onayla")
async def paketi_onayla(
    kod: str,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.KURAL_ONAYLA)),
) -> dict:
    """Paketi yürürlüğe koyar.

    Onay İNSAN eylemidir ve kim onayladığı kaydedilir; imzasız/otomatik
    etkinleştirme yolu bilinçli olarak yoktur.
    """
    paket = KAYIT.paketler.get(kod)
    if paket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, kod)

    dogrulanmamis = [
        k.id for k in paket.kurallar if any(not s.dogrulandi for s in k.kaynaklar)
    ]
    paket.durum = Durum.APPROVED
    paket.onaylayan = kimlik.kullanici_adi
    paket.onay_zamani = datetime.now(UTC).isoformat()

    await denetle(
        oturum, kiraci_id=kimlik.kiraci_id, aktor=kimlik.kullanici_adi,
        eylem="kural.onay", kaynak=f"{kod}@{paket.surum}",
        ayrinti={"icerik_ozeti": paket_ozeti(paket), "dogrulanmamis_kural": len(dogrulanmamis)},
    )
    await oturum.commit()
    return {
        "kod": kod,
        "durum": paket.durum.value,
        "onaylayan": paket.onaylayan,
        "uyari": (
            "Kaynakları doğrulanmamış kurallar onaylandı; hukuki inceleme gerekir."
            if dogrulanmamis else None
        ),
        "dogrulanmamis_kurallar": dogrulanmamis,
    }


@yonlendirici.post("/degerlendir", response_model=DegerlendirmeYaniti)
async def degerlendir(
    istek: DegerlendirmeIstegi,
    oturum: Oturum,
    dil: Dil,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.TARAMA_CALISTIR)),
) -> DegerlendirmeYaniti:
    paket = KAYIT.paketler.get(istek.paket)
    if paket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, istek.paket)

    # Onaylanmamış paket değerlendirilmez: taslak kuralla üretilen sonuç,
    # gerçek bir uyum kararıymış gibi raporlanabilirdi.
    if paket.durum is not Durum.APPROVED or not paket.onaylayan:
        raise HTTPException(status.HTTP_409_CONFLICT, "kural.paket_gecersiz")

    baglam = Baglam(ozellikler=dict(istek.ozellikler), kanitlar=set(istek.kanitlar))
    sonuclar = paketi_degerlendir(paket, baglam)

    await denetle(
        oturum, kiraci_id=kimlik.kiraci_id, aktor=kimlik.kullanici_adi,
        eylem="kural.degerlendirme", kaynak=f"{paket.kod}@{paket.surum}",
        ayrinti={"ozet": ozet(sonuclar), "bilinmeyen_ozellik": sorted(baglam.bilinmeyen)},
    )
    await oturum.commit()

    return DegerlendirmeYaniti(
        paket=paket.kod,
        paket_surumu=paket.surum,
        durum=paket.durum.value,
        ozet=ozet(sonuclar),
        satirlar=[
            DegerlendirmeSatiri(
                kural_id=d.kural_id, sonuc=d.sonuc.value, siddet=d.siddet.value,
                eksik_kanit=list(d.eksik_kanit), gerekce=list(d.gerekce),
                insan_incelemesi=d.insan_incelemesi,
            )
            for d in sonuclar
        ],
        uyari=(
            "Bilinmeyen özellikler UNKNOWN üretti; bunlar uyumlu sayılmaz."
            if baglam.bilinmeyen else None
        ),
    )
