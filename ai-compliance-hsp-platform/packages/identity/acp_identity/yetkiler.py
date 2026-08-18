"""Yetki kodları ve başlangıç rolleri.

Yetki koda gömülü sabit bir listedir; rol-yetki EŞLEMESİ veridedir. Böylece
yeni rol tanımlamak kod değişikliği gerektirmez, ama var olmayan bir yetkiye
rol bağlanamaz (test bunu zorlar).
"""
from __future__ import annotations

# Katman A — compliance
KURAL_OKU = "rule:read"
KURAL_ONAYLA = "rule:approve"
TARAMA_CALISTIR = "scan:run"
KANIT_OKU = "evidence:read"
DENETIM_OKU = "audit:read"

# Katman B — HSP
HSP_POLITIKA_OKU = "hsp:policy:read"
HSP_POLITIKA_YAZ = "hsp:policy:write"
HSP_KARAR_VER = "hsp:decide"
HSP_MAKBUZ_OKU = "hsp:receipt:read"

# Yönetim
KULLANICI_OKU = "user:read"
KULLANICI_YAZ = "user:write"

TUM_YETKILER = frozenset({
    KURAL_OKU, KURAL_ONAYLA, TARAMA_CALISTIR, KANIT_OKU, DENETIM_OKU,
    HSP_POLITIKA_OKU, HSP_POLITIKA_YAZ, HSP_KARAR_VER, HSP_MAKBUZ_OKU,
    KULLANICI_OKU, KULLANICI_YAZ,
})

# Başlangıç rolleri. "compliance_officer" kural ONAYLAYABİLİR ama HSP
# politikası yazamaz; ayrım bilinçlidir: hukuki uyum onayı ile insan hakları
# politikası yazma yetkisi aynı kişide toplanmamalıdır.
BASLANGIC_ROLLERI: dict[str, dict[str, object]] = {
    "sistem_yoneticisi": {
        "ad_tr": "Sistem Yöneticisi",
        "ad_en": "System Administrator",
        "yetkiler": sorted(TUM_YETKILER),
    },
    "compliance_officer": {
        "ad_tr": "Uyum Sorumlusu",
        "ad_en": "Compliance Officer",
        "yetkiler": [KURAL_OKU, KURAL_ONAYLA, TARAMA_CALISTIR, KANIT_OKU, DENETIM_OKU],
    },
    "hsp_yoneticisi": {
        "ad_tr": "HSP Politika Yöneticisi",
        "ad_en": "HSP Policy Manager",
        "yetkiler": [HSP_POLITIKA_OKU, HSP_POLITIKA_YAZ, HSP_MAKBUZ_OKU, KURAL_OKU],
    },
    "makine_istemcisi": {
        "ad_tr": "Makine İstemcisi",
        "ad_en": "Machine Client",
        "yetkiler": [HSP_KARAR_VER],
    },
    "denetci": {
        "ad_tr": "Salt Okunur Denetçi",
        "ad_en": "Read-only Auditor",
        "yetkiler": [KURAL_OKU, KANIT_OKU, DENETIM_OKU, HSP_MAKBUZ_OKU, HSP_POLITIKA_OKU],
    },
}
