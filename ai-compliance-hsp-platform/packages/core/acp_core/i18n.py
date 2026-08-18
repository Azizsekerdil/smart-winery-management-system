"""Türkçe/İngilizce mesajlar.

Harici i18n kütüphanesi bilinçli olarak kullanılmadı: sunucu tarafında
çevrilecek metin sayısı sınırlı ve anahtar bütünlüğü testle zorlanıyor.
"""
from __future__ import annotations

SOZLUK: dict[str, dict[str, str]] = {
    "tr": {
        "kimlik.gecersiz": "Kullanıcı adı veya parola hatalı.",
        "kimlik.kilitli": "Hesap geçici olarak kilitli.",
        "yetki.yok": "Bu işlem için yetkiniz yok.",
        "kiraci.ihlal": "Başka bir kiracının kaydına erişilemez.",
        "kural.paket_gecersiz": "Kural paketi geçersiz veya onaylanmamış.",
        "hsp.izin_verildi": "Eylem izinli.",
        "hsp.reddedildi": "Eylem reddedildi.",
        "hsp.inceleme": "Eylem insan incelemesi gerektiriyor.",
    },
    "en": {
        "kimlik.gecersiz": "Invalid username or password.",
        "kimlik.kilitli": "Account is temporarily locked.",
        "yetki.yok": "You do not have permission for this action.",
        "kiraci.ihlal": "Records of another tenant cannot be accessed.",
        "kural.paket_gecersiz": "Rule pack is invalid or not approved.",
        "hsp.izin_verildi": "Action allowed.",
        "hsp.reddedildi": "Action denied.",
        "hsp.inceleme": "Action requires human review.",
    },
}

DILLER = tuple(SOZLUK)


def dil_sec(accept_language: str | None) -> str:
    """Accept-Language başlığından desteklenen ilk dili seçer."""
    if not accept_language:
        return "tr"
    for parca in accept_language.split(","):
        kod = parca.split(";")[0].strip().lower()[:2]
        if kod in SOZLUK:
            return kod
    return "tr"


def cevir(anahtar: str, dil: str = "tr") -> str:
    return SOZLUK.get(dil, SOZLUK["tr"]).get(anahtar, anahtar)
