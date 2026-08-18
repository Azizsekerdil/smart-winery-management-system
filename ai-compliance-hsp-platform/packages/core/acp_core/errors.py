"""Alan hataları. HTTP katmanı bunları çevirir; iş mantığı FastAPI'ye bağlı değildir."""
from __future__ import annotations


class AcpHata(Exception):
    kod = "acp.hata"


class YetkiYok(AcpHata):
    kod = "acp.yetki_yok"


class KimlikDogrulanamadi(AcpHata):
    kod = "acp.kimlik_dogrulanamadi"


class KiraciAyrimiIhlali(AcpHata):
    """Bir kiracının kaydına başka kiracı adına erişim denemesi."""

    kod = "acp.kiraci_ayrimi_ihlali"


class KuralPaketiGecersiz(AcpHata):
    kod = "acp.kural_paketi_gecersiz"
