"""HSP eylem taksonomisi ve hak etiketleri.

Üç alan birbirinin yerine geçmez: bir sistemin bir veriyi ÖĞRENME yetkisi,
o veriye dayanarak KARAR verme veya insanın dünyasında EYLEME geçme yetkisini
kendiliğinden içermez. Sistemlerin çoğu tam da bu sıçramayı sessizce yapar.
"""
from __future__ import annotations

from enum import StrEnum


class Alan(StrEnum):
    KNOW = "KNOW"
    DECIDE = "DECIDE"
    ACT = "ACT"


class Karar(StrEnum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    REVIEW = "REVIEW"


class Duyarlilik(StrEnum):
    """Hak etiketi. Bilgi akışı kontrolü bu etikete göre yapılır."""

    GENEL = "PUBLIC"
    KISISEL = "PERSONAL"
    HASSAS = "SENSITIVE"          # GDPR m.9 / KVKK m.6 özel nitelikli
    BIYOMETRIK = "BIOMETRIC"
    NORO = "NEURAL"               # nöroveri
    DAVRANIS = "BEHAVIORAL"


# Etkisi geri alınamayan veya insan üzerinde doğrudan sonuç doğuran eylemler.
# Bunlar hiçbir koşulda sessiz ALLOW almaz; en iyi ihtimalle REVIEW'dur.
GERI_ALINAMAZ_EYLEMLER = frozenset({
    "fiziksel_temas", "ilac_uygulama", "para_transferi", "sozlesme_imzalama",
    "kamu_karari_uygulama", "veri_ifsasi", "biyometrik_kayit_olusturma",
    "noro_uyarim",
})

# İnsan onayı olmadan asla otomatik yürütülmeyecek alanlar.
ZORUNLU_INSAN_ONAYI = frozenset({"ACT"})
