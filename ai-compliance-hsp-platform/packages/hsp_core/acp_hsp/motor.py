"""HSP karar motoru — eylemden ÖNCE çalışır.

Karar sırası (her biri bir sonrakini gölgeleyebilir):

1. Makine pasaportunda beyan edilmemiş eylem  -> DENY
2. Politikada açık DENY kuralı                -> DENY
3. Geri alınamaz eylem / zorunlu insan onayı  -> en iyi ihtimalle REVIEW
4. Koşulları sağlayan açık ALLOW kuralı       -> ALLOW
5. Hiçbiri                                    -> politikanın varsayılanı (DENY)

Fail-open yoktur: politika bulunamazsa, süresi dolmuşsa veya iptal edilmişse
sonuç DENY olur. Sessiz geçiş HSP ihlalidir.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from acp_core.hashing import sha256_nesne

from .hrpl import HrplPolitikasi
from .manifest import MakinePasaportu
from .taksonomi import GERI_ALINAMAZ_EYLEMLER, Alan, Duyarlilik, Karar


@dataclass(frozen=True)
class EylemIstegi:
    makine_id: str
    ozne_id: str
    alan: Alan
    eylem: str
    amac: str = ""
    hukuki_dayanak: str = ""
    duyarlilik: Duyarlilik = Duyarlilik.GENEL
    geri_alinabilir: bool = True
    insan_onayi_var: bool = False


@dataclass(frozen=True)
class HspKarari:
    karar: Karar
    gerekce: tuple[str, ...]
    politika_surumu: str
    kural_id: str | None = None
    yetenek_belirteci: str | None = None
    gecerlilik_bitisi: datetime | None = None

    @property
    def izinli(self) -> bool:
        return self.karar is Karar.ALLOW


@dataclass
class YetenekBelirteci:
    """Rights Capability Token — tek eylem, kısa ömür, tek kullanım.

    Belirteç eylemin kendisine baglidir: baska bir eylem icin kullanilamaz.
    """

    deger: str
    makine_id: str
    ozne_id: str
    eylem: str
    alan: Alan
    bitis: datetime
    kullanildi: bool = False
    iptal: bool = False

    def gecerli_mi(self, simdi: datetime | None = None) -> tuple[bool, str]:
        an = simdi or datetime.now(UTC)
        if self.iptal:
            return False, "belirtec iptal edilmis"
        if self.kullanildi:
            return False, "belirtec zaten kullanilmis"
        if an >= self.bitis:
            return False, "belirtecin suresi dolmus"
        return True, "gecerli"


@dataclass
class BelirtecDeposu:
    """Bellek ici belirtec deposu (Phase 8de kalici depoya tasinacak)."""

    _kayit: dict[str, YetenekBelirteci] = field(default_factory=dict)

    def uret(self, istek: EylemIstegi, saniye: int = 120) -> YetenekBelirteci:
        bitis = datetime.now(UTC) + timedelta(seconds=saniye)
        deger = sha256_nesne({
            "m": istek.makine_id, "o": istek.ozne_id, "e": istek.eylem,
            "a": istek.alan.value, "b": bitis.isoformat(),
        })
        belirtec = YetenekBelirteci(
            deger=deger, makine_id=istek.makine_id, ozne_id=istek.ozne_id,
            eylem=istek.eylem, alan=istek.alan, bitis=bitis,
        )
        self._kayit[deger] = belirtec
        return belirtec

    def tuket(self, deger: str, istek: EylemIstegi) -> tuple[bool, str]:
        belirtec = self._kayit.get(deger)
        if belirtec is None:
            return False, "belirtec bulunamadi"
        if (belirtec.makine_id, belirtec.ozne_id, belirtec.eylem, belirtec.alan) != (
            istek.makine_id, istek.ozne_id, istek.eylem, istek.alan
        ):
            return False, "belirtec bu eyleme ait degil"
        gecerli, neden = belirtec.gecerli_mi()
        if not gecerli:
            return False, neden
        belirtec.kullanildi = True
        return True, "tuketildi"

    def iptal_et(self, deger: str) -> bool:
        belirtec = self._kayit.get(deger)
        if belirtec is None:
            return False
        belirtec.iptal = True
        return True


_DUYARLILIK_SIRASI = {
    Duyarlilik.GENEL: 0, Duyarlilik.KISISEL: 1, Duyarlilik.DAVRANIS: 2,
    Duyarlilik.HASSAS: 3, Duyarlilik.BIYOMETRIK: 4, Duyarlilik.NORO: 5,
}


def karar_ver(
    istek: EylemIstegi,
    politika: HrplPolitikasi | None,
    pasaport: MakinePasaportu | None,
) -> HspKarari:
    gerekce: list[str] = []

    if politika is None:
        return HspKarari(Karar.DENY, ("ozne icin politika bulunamadi; fail-closed",), "-")
    if politika.ozne_id != istek.ozne_id:
        return HspKarari(Karar.DENY, ("politika baska bir ozneye ait",), politika.surum)

    # 1. Beyan denetimi
    if pasaport is None:
        return HspKarari(Karar.DENY, ("makine pasaportu yok",), politika.surum)
    beyan = pasaport.eylem_bul(istek.eylem, istek.alan)
    if beyan is None:
        return HspKarari(
            Karar.DENY,
            (f"{istek.eylem} eylemi {istek.alan.value} alaninda beyan edilmemis",),
            politika.surum,
        )
    gerekce.append("eylem pasaportta beyan edilmis")

    eslesen = politika.eslesen(istek.alan, istek.eylem)

    # 2. Acik yasak her seyi golgeler
    for kural in eslesen:
        if kural.etki is Karar.DENY:
            return HspKarari(
                Karar.DENY, (*gerekce, f"politika kurali yasakliyor: {kural.id}"),
                politika.surum, kural.id,
            )

    # 3. Geri alinamazlik ve insan onayi
    geri_alinamaz = (not istek.geri_alinabilir) or istek.eylem in GERI_ALINAMAZ_EYLEMLER
    if geri_alinamaz and not istek.insan_onayi_var:
        return HspKarari(
            Karar.REVIEW,
            (*gerekce, "geri alinamaz eylem insan onayi olmadan yurutulemez"),
            politika.surum,
        )

    # 4. Izin kurallari
    for kural in eslesen:
        if kural.etki is Karar.REVIEW:
            return HspKarari(
                Karar.REVIEW, (*gerekce, f"kural insan incelemesi istiyor: {kural.id}"),
                politika.surum, kural.id,
            )
        if kural.etki is not Karar.ALLOW:
            continue

        k = kural.kosul
        if k.amac and istek.amac not in k.amac:
            gerekce.append(f"{kural.id}: amac kapsam disi")
            continue
        if k.hukuki_dayanak and istek.hukuki_dayanak not in k.hukuki_dayanak:
            gerekce.append(f"{kural.id}: hukuki dayanak kapsam disi")
            continue
        if k.azami_duyarlilik is not None and (
            _DUYARLILIK_SIRASI[istek.duyarlilik] > _DUYARLILIK_SIRASI[k.azami_duyarlilik]
        ):
            gerekce.append(f"{kural.id}: veri duyarliligi izinli seviyenin ustunde")
            continue
        if k.geri_alinabilir_olmali and not istek.geri_alinabilir:
            gerekce.append(f"{kural.id}: eylem geri alinabilir degil")
            continue
        if k.insan_onayi_gerekli and not istek.insan_onayi_var:
            return HspKarari(
                Karar.REVIEW, (*gerekce, f"{kural.id}: insan onayi bekleniyor"),
                politika.surum, kural.id,
            )
        return HspKarari(
            Karar.ALLOW, (*gerekce, f"{kural.id}: kosullar saglandi"),
            politika.surum, kural.id,
        )

    # 5. Varsayilan
    return HspKarari(
        politika.varsayilan,
        (*gerekce, "eslesen izin kurali yok; politika varsayilani uygulandi"),
        politika.surum,
    )
