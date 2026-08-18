"""HSP uç noktaları: politika, pasaport ve eylem öncesi karar."""
from __future__ import annotations

import json

from acp_core.audit import denetle, makbuz_yaz
from acp_core.i18n import cevir
from acp_core.models import HakMakbuzu
from acp_hsp.hrpl import HrplPolitikasi
from acp_hsp.manifest import MakinePasaportu
from acp_hsp.motor import EylemIstegi, karar_ver
from acp_hsp.taksonomi import Karar
from acp_identity import yetkiler as Y
from acp_identity.kapsam import Kimlik
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from ..bagimliliklar import Dil, Oturum, yetki_gerekli
from ..kayit import KAYIT
from ..semalar import HspKararIstegi, HspKararYaniti

yonlendirici = APIRouter(prefix="/api/v1/hsp", tags=["hsp"])

MESAJ = {
    Karar.ALLOW: "hsp.izin_verildi",
    Karar.DENY: "hsp.reddedildi",
    Karar.REVIEW: "hsp.inceleme",
}


@yonlendirici.put("/politika")
async def politika_yaz(
    politika: HrplPolitikasi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.HSP_POLITIKA_YAZ)),
) -> dict:
    KAYIT.politikalar[politika.ozne_id] = politika
    await denetle(
        oturum, kiraci_id=kimlik.kiraci_id, aktor=kimlik.kullanici_adi,
        eylem="hsp.politika_yaz", kaynak=politika.ozne_id,
        ayrinti={"surum": politika.surum, "kural_sayisi": len(politika.kurallar)},
    )
    await oturum.commit()
    return {"ozne_id": politika.ozne_id, "surum": politika.surum}


@yonlendirici.put("/pasaport")
async def pasaport_yaz(
    pasaport: MakinePasaportu,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.HSP_POLITIKA_YAZ)),
) -> dict:
    KAYIT.pasaportlar[pasaport.makine_id] = pasaport
    await denetle(
        oturum, kiraci_id=kimlik.kiraci_id, aktor=kimlik.kullanici_adi,
        eylem="hsp.pasaport_yaz", kaynak=pasaport.makine_id,
        ayrinti={"eylem_sayisi": len(pasaport.eylemler), "imzali": pasaport.imza is not None},
    )
    await oturum.commit()
    return {"makine_id": pasaport.makine_id, "eylem_sayisi": len(pasaport.eylemler)}


@yonlendirici.post("/karar", response_model=HspKararYaniti)
async def karar(
    istek: HspKararIstegi,
    oturum: Oturum,
    dil: Dil,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.HSP_KARAR_VER)),
) -> HspKararYaniti:
    """Eylemden ÖNCE çağrılır ve her çağrı bir hak makbuzu üretir.

    Makbuz DENY ve REVIEW durumunda da yazılır: reddedilen bir talebin izi
    kalmasaydı, insan kendisi hakkında ne istendiğini hiç öğrenemezdi.
    """
    eylem_istegi = EylemIstegi(
        makine_id=istek.makine_id, ozne_id=istek.ozne_id, alan=istek.alan,
        eylem=istek.eylem, amac=istek.amac, hukuki_dayanak=istek.hukuki_dayanak,
        duyarlilik=istek.duyarlilik, geri_alinabilir=istek.geri_alinabilir,
        insan_onayi_var=istek.insan_onayi_var,
    )
    sonuc = karar_ver(
        eylem_istegi,
        KAYIT.politikalar.get(istek.ozne_id),
        KAYIT.pasaportlar.get(istek.makine_id),
    )

    belirtec = None
    if sonuc.karar is Karar.ALLOW:
        belirtec = KAYIT.belirtecler.uret(eylem_istegi).deger

    makbuz = await makbuz_yaz(
        oturum, kiraci_id=kimlik.kiraci_id, ozne_id=istek.ozne_id,
        makine_id=istek.makine_id, alan=istek.alan.value, eylem=istek.eylem,
        karar=sonuc.karar.value, gerekce=list(sonuc.gerekce),
        politika_surumu=sonuc.politika_surumu,
    )
    await denetle(
        oturum, kiraci_id=kimlik.kiraci_id, aktor=kimlik.kullanici_adi,
        eylem="hsp.karar", kaynak=f"{istek.makine_id}->{istek.ozne_id}",
        sonuc=sonuc.karar.value,
        ayrinti={"alan": istek.alan.value, "eylem": istek.eylem, "makbuz": makbuz.id},
    )
    await oturum.commit()

    return HspKararYaniti(
        karar=sonuc.karar.value,
        mesaj=cevir(MESAJ[sonuc.karar], dil),
        gerekce=list(sonuc.gerekce),
        politika_surumu=sonuc.politika_surumu,
        kural_id=sonuc.kural_id,
        yetenek_belirteci=belirtec,
        makbuz_id=makbuz.id,
        makbuz_ozeti=makbuz.ozet,
    )


@yonlendirici.get("/makbuzlar/{ozne_id}")
async def makbuzlar(
    ozne_id: str,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.HSP_MAKBUZ_OKU)),
) -> list[dict]:
    """Bir insanın kendisi hakkında verilen kararların dökümü."""
    sonuc = await oturum.execute(
        select(HakMakbuzu)
        .where(HakMakbuzu.kiraci_id == kimlik.kiraci_id, HakMakbuzu.ozne_id == ozne_id)
        .order_by(HakMakbuzu.sira)
    )
    return [
        {
            "id": m.id, "sira": m.sira, "zaman": m.zaman.isoformat(),
            "makine_id": m.makine_id, "alan": m.alan, "eylem": m.eylem,
            "karar": m.karar, "gerekce": json.loads(m.gerekce),
            "politika_surumu": m.politika_surumu, "ozet": m.ozet,
        }
        for m in sonuc.scalars()
    ]


@yonlendirici.post("/belirtec/tuket")
async def belirtec_tuket(
    deger: str,
    istek: HspKararIstegi,
    kimlik: Kimlik = Depends(yetki_gerekli(Y.HSP_KARAR_VER)),
) -> dict:
    """Yetenek belirtecini tüketir. Tek kullanımlıktır; ikinci çağrı reddedilir."""
    eylem_istegi = EylemIstegi(
        makine_id=istek.makine_id, ozne_id=istek.ozne_id, alan=istek.alan,
        eylem=istek.eylem,
    )
    tamam, neden = KAYIT.belirtecler.tuket(deger, eylem_istegi)
    if not tamam:
        raise HTTPException(status.HTTP_403_FORBIDDEN, neden)
    return {"durum": "tuketildi"}
