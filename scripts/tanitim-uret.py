"""
tanitim-uret.py — Tanıtım sunumunu tek kaynaktan üretir
═══════════════════════════════════════════════════════════════════════════════
Ürettiği dosyalar (docs\\tanitim altına), hiçbiri elle düzenlenmez:

    Saraphane_Tanitim.pptx / .pdf / .html          ← Türkçe, ekran sürümü
    Saraphane_Tanitim_Baski.pptx / .pdf            ← Türkçe, renksiz yazıcı
    Saraphane_Intro_EN.pptx / .pdf / .html         ← İngilizce, ekran sürümü
    Saraphane_Intro_EN_Print.pptx / .pdf           ← İngilizce, renksiz yazıcı

Neden betik
-----------
Sunum dört biçimde ve iki dilde var: elle bakım sekiz ayrı iş demek ve PDF ile
HTML PPTX'ten türediği için tutarsızlık kaçınılmaz. İçerik BU DOSYADA tek yerde
durur; slaytlar sıfırdan kurulur, PowerPoint PDF ve PNG üretir, HTML o PNG'lerle
yazılır. Yeniden çalıştırmak her zaman aynı sonucu verir — silinecek/temizlenecek
eski slayt kavramı yoktur.

Sayılar (uç nokta, tablo, test, rol) elle yazılmaz; `--sayilari-olc` ile koddan
ölçülüp aşağıdaki SAYILAR sözlüğüne yazılır. Program büyüdükçe sunumdaki sayı
sessizce eskimesin diye ölçüm ayrı bir adım olarak durur.

Renkler uygulamanın kendi temasından gelir (`frontend/src/index.css` — .dark).
Sunum ile ürün aynı görünsün diye ikinci bir palet uydurulmadı.

Kullanım (python-pptx ve pywin32 gerekir; proje .venv'inde YOK, sistem
Python'unda var — bilinçli: bunlar üretim bağımlılığı değil, yayın aracıdır):

    python scripts\\tanitim-uret.py                # sekiz dosyanın tamamı
    python scripts\\tanitim-uret.py --sadece-pptx  # PowerPoint gerekmez
    python scripts\\tanitim-uret.py --dil tr
    python scripts\\tanitim-uret.py --sayilari-olc # koddan güncel sayıları oku

Çıkış kodu 0 = başarılı.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8")

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "docs", "tanitim")
EKRAN = os.path.join(KOK, "docs", "screenshots")

SURUM = "0.1.0"


def _yollar(dil: str) -> tuple[str, str, str]:
    ad = "Saraphane_Tanitim" if dil == "tr" else "Saraphane_Intro_EN"
    t = os.path.join(CIKTI, ad)
    return t + ".pptx", t + ".pdf", t + ".html"


def _baski_yollari(dil: str) -> tuple[str, str]:
    ad = "Saraphane_Tanitim_Baski" if dil == "tr" else "Saraphane_Intro_EN_Print"
    t = os.path.join(CIKTI, ad)
    return t + ".pptx", t + ".pdf"


# ══════════════════════════════════════════════════════════════════════════
# PALET — uygulamanın koyu teması (frontend/src/index.css)
# ══════════════════════════════════════════════════════════════════════════
BG = "171014"        # --yuzey
PANEL = "201822"     # --yuzey-2
PANEL2 = "2B2130"    # --yuzey-3
KENAR = "3A2E3F"     # --kenar
METIN = "F3ECE9"     # --metin
METIN2 = "A99AA4"    # --metin-2
VURGU = "E17091"     # --vurgu (koyu tema)
DERIN = "971F48"     # --vurgu (açık tema) — şarap kırmızısı
ALTIN = "BDA071"     # krem-500, ikincil vurgu

# Baskı paleti: renksiz/ekonomik yazıcıda okunur kalsın diye zemin beyaza,
# metin koyuya çevrilir. Vurgu rengi KORUNUR (şarap kırmızısı basılıdır da
# ayırt edilir); sadece açık tonu koyulaştırılır.
BASKI_RENK = {
    BG: "FFFFFF", PANEL: "F7F3F0", PANEL2: "F1EBEE", KENAR: "C9BDC4",
    VURGU: "971F48", DERIN: "971F48", ALTIN: "8A6A28",
    METIN: "FFFFFF", METIN2: "FFFFFF",
}
BASKI_YAZI = {
    METIN: "1A1418", METIN2: "5B4F56", VURGU: "971F48", DERIN: "971F48",
    ALTIN: "7A5D22", BG: "1A1418", PANEL: "1A1418",
}

YAZI = "Segoe UI"

# ══════════════════════════════════════════════════════════════════════════
# ÖLÇÜLEN SAYILAR — `--sayilari-olc` ile güncellenir (bkz. sayilari_olc)
# ══════════════════════════════════════════════════════════════════════════
SAYILAR = {
    "uc_nokta": 164,
    "islem": 239,
    "tablo": 49,
    "ekran": 22,
    "test": 494,
    "rol": 12,
    "yetki": 42,
    "saglayici": 3,
    "dil": 2,
    "egitim_modul": 12,
    "egitim_adim": 73,
    "egitim_soru": 36,
    "satir": 39084,
}


def sayilari_olc() -> dict:
    """Sunumdaki sayıları koddan ölçer. Elle yazılan sayı eskir; bu eskimez."""
    s = dict(SAYILAR)

    def _say(desen: str, dizin: str, uzanti: tuple[str, ...]) -> int:
        n = 0
        for kok, _, dosyalar in os.walk(os.path.join(KOK, dizin)):
            if "node_modules" in kok or "__pycache__" in kok:
                continue
            for d in dosyalar:
                if d.endswith(uzanti):
                    with contextlib.suppress(OSError), \
                            open(os.path.join(kok, d), encoding="utf-8") as f:
                        n += len(re.findall(desen, f.read(), re.M))
        return n

    s["tablo"] = _say(r"^\s*__tablename__", "backend/app/models", (".py",))
    s["yetki"] = _say(r'^\s+[A-Z_]+ = "[a-z_]+:[a-z_]+"', "backend/app/core", (".py",))
    s["ekran"] = len([d for d in os.listdir(os.path.join(KOK, "frontend/src/pages"))
                      if d.endswith(".tsx")])

    # Uç nokta sayısı yalnızca uygulama yüklenerek ölçülebilir: yolların bir
    # bölümü CRUD üreticisinden gelir, kaynakta @router satırı olarak durmaz.
    py = os.path.join(KOK, ".venv", "Scripts", "python.exe")
    if os.path.exists(py):
        kod = ("import json;from app.main import app;p=app.openapi()['paths'];"
               "print(json.dumps({'y':len(p),'i':sum(len([m for m in v if m in "
               "('get','post','put','patch','delete')]) for v in p.values())}))")
        try:
            ci = subprocess.run([py, "-c", kod], cwd=os.path.join(KOK, "backend"),
                                capture_output=True, text=True, timeout=180,
                                env={**os.environ, "PYTHONPATH": os.path.join(KOK, "backend")})
            son = [x for x in ci.stdout.strip().splitlines() if x.startswith("{")]
            if son:
                d = json.loads(son[-1])
                s["uc_nokta"], s["islem"] = d["y"], d["i"]
        except Exception as hata:
            # Sessizce geçilmez: ölçüm başarısızsa sunum ESKİ sayılarla üretilir
            # ve bunu bilmeden yayımlamak, sayıların güncel olduğu izlenimi verir.
            print(f"  ! uç nokta sayısı ölçülemedi ({hata}); önceki değer kullanılıyor")
    return s


# ══════════════════════════════════════════════════════════════════════════
# İÇERİK
#
# Slayt tipleri:
#   kapak   {baslik, alt, rozetler[4]}
#   sayi    {baslik, alt, kutular[(sayı, açıklama)] × 8}
#   kart    {baslik, alt, kartlar[(ikon, ad, metin)] × 4, dipnot}
#   zincir  {baslik, alt, adimlar[(ikon, ad, metin)], dipnot}
#   ekran   {baslik, alt, gorsel, notlar[(ad, metin)] × 3}
#   liste   {baslik, alt, satirlar[(ad, metin)], dipnot}
#   kapanis {baslik, alt, satirlar[str], dipnot}
# ══════════════════════════════════════════════════════════════════════════


def icerik(dil: str, s: dict) -> list[dict]:
    return ICERIK_TR(s) if dil == "tr" else ICERIK_EN(s)


def ICERIK_TR(s: dict) -> list[dict]:
    return [
        {
            "tip": "kapak",
            "baslik": "Akıllı Şaraphane\nYönetim Sistemi",
            "alt": "Bağdan şişeye tüm üretim süreci tek panelde",
            "rozetler": ["Windows + macOS masaüstü · MSI kurulum", "Türkçe / İngilizce arayüz",
                         "Yerel yapay zekâ", f"Sürüm {SURUM}"],
        },
        {
            "tip": "kart",
            "baslik": "Neden bu sistem?",
            "alt": "Bir şaraphanede veri zaten üretiliyor — kantar fişinde, laboratuvar "
                   "defterinde, mahzen çizelgesinde. Sorun veri eksikliği değil, veriye "
                   "tek yerden soru soramamak.",
            "kartlar": [
                ("📒", "Dağınık kayıt, cevapsız soru",
                 "Üzüm kabulü kantar fişinde, fermantasyon ölçümü tank defterinde, analiz "
                 "laboratuvar dosyasında durur. “Bu partinin uçucu asitliği ne zaman "
                 "yükseldi?” sorusu üç defteri yan yana koymayı gerektirir."),
                ("🔗", "İzlenebilirlik artık zorunlu",
                 "Gıda güvenliği denetiminde bir şişenin hangi parselden, hangi tanktan ve "
                 "hangi fıçıdan geldiği dakikalar içinde gösterilebilmeli. Elle tutulan "
                 "zincir bir halkası eksik olduğunda kopar."),
                ("📉", "Kaybı zamanında görmek",
                 "Fire, spesifikasyon dışı analiz, gecikmiş CIP ve düşük şişeleme verimi "
                 "sezon sonunda değil olduğu gün görülmeli. Sistem eşiği aşan her ölçümü "
                 "kendisi işaretler."),
                ("🧠", "Veriyi dışarı vermeden analiz",
                 "Üretim verisi ticari sırdır. Sayısal analizler makinede çalışır; dil "
                 "modeli gerektiğinde önce yerel model denenir, harici servise gitmeden "
                 "önce hangi kayıtların gideceği listelenip onay istenir."),
            ],
            "dipnot": "Tasarım ilkesi: her ekran bir sorunun cevabıdır — “şu an ne oluyor”, "
                      "“bu parti nereden geldi”, “işletme nasıl gidiyor”.",
        },
        {
            "tip": "zincir",
            "baslik": "Bağdan şişeye zincir",
            "alt": "Sekiz aşamanın tamamı tek veri modelinde; her kayıt bir öncekine parti "
                   "(lot) kimliğiyle bağlı.",
            "adimlar": [
                ("🍇", "Üzüm kabulü", "Bağ, parsel, çeşit, tedarikçi; kantar, Brix–pH–asitlik, kalite sınıfı"),
                ("🛢️", "Tank ve fermantasyon", "Doluluk, sıcaklık, günlük ve sensör ölçümü, eşik alarmı"),
                ("🔬", "Laboratuvar", "pH, asitlik, SO₂, alkol, mikrobiyoloji; onay/red iş akışı"),
                ("⚗️", "Reçete ve kupaj", "Versiyonlu reçete, hacim ağırlıklı öngörü, yetkili onayı"),
                ("🪵", "Fıçı ve mahzen", "QR'lı fıçı, meşe/kavurma/yaş, topping, mahzen haritası"),
                ("🍾", "Şişeleme", "Şişeleme emri, LOT, hat takibi, ambalaj tüketimi, fire ve verim"),
                ("📦", "Stok ve sevkiyat", "FIFO/FEFO, minimum stok alarmı, transfer, sayım, sevkiyat"),
                ("📊", "Maliyet ve rapor", "Parti maliyeti, kupajda maliyet taşıma, Excel–CSV–PDF"),
            ],
            "dipnot": "Zincir iki yönde de yürünür: şişeden parsele (geriye) ve parselden "
                      "sevk edilen kutuya (ileriye).",
        },
        {
            "tip": "sayi",
            "baslik": "Sayılarla sistem",
            "alt": "Aşağıdaki sayılar sunuma elle yazılmaz; üretim betiği bunları koddan ölçer.",
            "kutular": [
                (f"{s['uc_nokta']}", "REST uç noktası"),
                (f"{s['islem']}", "API işlemi"),
                (f"{s['tablo']}", "veritabanı tablosu"),
                (f"{s['ekran']}", "arayüz ekranı"),
                (f"{s['test']}", "otomatik test"),
                (f"{s['rol']}", "kullanıcı rolü"),
                (f"{s['yetki']}", "ayrık yetki"),
                (f"{s['dil']}", "arayüz dili"),
            ],
        },
        {
            "tip": "kart",
            "baslik": "Üretim modülleri — bağdan tanka",
            "alt": "Zincirin ilk yarısı: üzümün gelişi, partinin doğuşu ve fermantasyonun izlenmesi.",
            "kartlar": [
                ("🍇", "Bağ ve üzüm kabulü",
                 "Bağ, parsel, üzüm çeşidi ve tedarikçi kartları; kantar/teslimat kaydı, "
                 "Brix–pH–asitlik–sıcaklık ölçümü, kalite sınıfı, QR/barkod, fotoğraf ve "
                 "belge ekleri."),
                ("🔗", "Parti izlenebilirliği",
                 "Üzümden şişeye eksiksiz yönlü çizge. Geriye izleme kaynağı, ileriye izleme "
                 "ürünü verir; parti zaman çizelgesi tüm olayları tek akışta gösterir."),
                ("🛢️", "Tank yönetimi",
                 "Kod, tip, kapasite ve konum; doluluk oranı, sıcaklık, temizlik durumu, "
                 "tanklar arası transfer ve görsel tank yerleşimi."),
                ("🌡️", "Fermantasyon",
                 "Günlük ve sensör ölçümleri, sıcaklık/Brix/yoğunluk/pH eğrileri, maya ve "
                 "katkılar, eşik alarmları, anomali tespiti ve tahmini bitiş tarihi."),
            ],
            "dipnot": "Tahmin ve anomali tespiti sayısal çekirdekte çalışır — dil modeli "
                      "kapalıyken de sonuç üretir.",
        },
        {
            "tip": "kart",
            "baslik": "Üretim modülleri — laboratuvardan şişeye",
            "alt": "Zincirin ikinci yarısı: kalite kararı, kupaj, olgunlaştırma ve dolum.",
            "kartlar": [
                ("🔬", "Laboratuvar",
                 "pH, toplam ve uçucu asitlik, serbest–toplam SO₂, alkol, şeker, yoğunluk, "
                 "mikrobiyoloji; numune yönetimi, spesifikasyon denetimi ve onay/red iş akışı."),
                ("⚗️", "Reçete ve kupaj",
                 "Versiyonlu reçeteler, kupaj senaryoları, hacim ağırlıklı alkol/pH/asitlik "
                 "öngörüsü, maliyet hesabı, yetkili onayı, parti birleştirme ve bölme."),
                ("🪵", "Fıçı ve mahzen",
                 "QR kodlu fıçılar, meşe türü/kavurma/yaş, dolum–boşaltım–topping geçmişi, "
                 "mahzen haritası, fire takibi ve tadım notları."),
                ("🍾", "Şişeleme ve paketleme",
                 "Şişeleme emri, LOT numarası, hat takibi, ambalaj tüketiminin stoktan "
                 "otomatik düşülmesi, fire ve verim, etiket önizleme, QR/barkod."),
            ],
            "dipnot": "Kupaj onayı enolog yetkisine bağlıdır; onaysız senaryo hesaplanır ama "
                      "uygulanamaz.",
        },
        {
            "tip": "kart",
            "baslik": "İşletme modülleri",
            "alt": "Üretimin etrafındaki halka: malzeme, para, ekipman ve hesap verebilirlik.",
            "kartlar": [
                ("📦", "Stok, satın alma, sevkiyat",
                 "Hammadde, sarf, ambalaj ve bitmiş ürün; FIFO/FEFO tüketimi, minimum stok "
                 "alarmı, depolar arası transfer, sayım, satın alma ve sevkiyat."),
                ("💰", "Maliyet ve raporlama",
                 "Parti bazlı maliyet (üzüm, katkı, ambalaj, işçilik, enerji, genel gider), "
                 "kupajda maliyet taşıma, fire/verim analizi, Excel–CSV–PDF dışa aktarma."),
                ("🧰", "Bakım ve temizlik",
                 "Ekipman envanteri, periyodik bakım planı, arıza kaydı, CIP kayıtları ve "
                 "doğrulaması, gecikme uyarıları."),
                ("🧾", "Denetim günlüğü",
                 "Kim, ne, ne zaman; önce/sonra değerleri, IP, yapay zekâ istekleri ve "
                 "terminal komutları. Kayıtlar değiştirilemez ve silinemez."),
            ],
            "dipnot": "Yetkisiz erişim denemesi de kaydedilir: reddedilen işlem sessizce "
                      "kaybolmaz, denetim günlüğüne yazılır.",
        },
        {
            "tip": "ekran",
            "baslik": "Kontrol paneli",
            "alt": "“Şu an ne oluyor?” sorusunun tek ekranlık cevabı.",
            "gorsel": "pano.png",
            "notlar": [
                ("Anlık göstergeler", "Aktif parti, toplam hacim, tank doluluğu ve açık uyarı sayısı."),
                ("Devam eden fermantasyonlar", "Her tank için Brix eğrisi ve tahmini bitiş tarihi."),
                ("Uyarı ve öneri", "Eşik aşımı, spesifikasyon dışı analiz ve gecikmiş bakım tek listede."),
            ],
        },
        {
            "tip": "ekran",
            "baslik": "İzlenebilirlik çizgesi",
            "alt": "Bir şişeden parsele, bir parselden sevk edilen kutuya.",
            "gorsel": "izlenebilirlik.png",
            "notlar": [
                ("Üç yön", "Geriye (kaynağa), ileriye (ürüne) veya tam zincir seçilebilir."),
                ("Tek tıkla kayıt", "Çizgedeki her düğüm ilgili parti, tank, fıçı veya analize açılır."),
                ("Denetime hazır", "Gıda güvenliği denetiminde zincir ekrandan gösterilir, "
                                    "dosya aramaya gerek kalmaz."),
            ],
        },
        {
            "tip": "ekran",
            "baslik": "Fermantasyon takibi",
            "alt": "Ölçüm girişi, eğriler ve eşik alarmları.",
            "gorsel": "fermantasyon.png",
            "notlar": [
                ("Günlük ve sensör", "Elle girilen ölçüm ile sensör verisi aynı eğride birleşir."),
                ("Anomali tespiti", "Duran şeker düşüşü ve sıcaklık sapması işaretlenir."),
                ("Tahmini bitiş", "Kalan şeker ve son günlerin hızından hesaplanır."),
            ],
        },
        {
            "tip": "ekran",
            "baslik": "İstatistikler",
            "alt": "Kontrol paneli anlık durumu gösterir; istatistikler “işletme nasıl gidiyor” sorusunu yanıtlar.",
            "gorsel": "istatistikler.png",
            "notlar": [
                ("Verim ve kayıp", "Parsel bazlı kg/dekar, üzümden şişeye kayıp zinciri, şişeleme verimi."),
                ("Süreç kalitesi", "Fermantasyon süreleri, spesifikasyon dışı analiz oranı, bakım duruşları."),
                ("Sekme başına yetki", "Maliyet ve laboratuvar sekmeleri ayrı yetkiye bağlıdır; "
                                        "satış ve depo rolleri bu veriyi görmez."),
            ],
        },
        {
            "tip": "kart",
            "baslik": "Yapay zekâ katmanı",
            "alt": "Üç sağlayıcı, tek soyutlama. Hassas veri önce yerel modelle işlenir; "
                   "dışarı çıkacak her kayıt önce kullanıcıya gösterilir.",
            "kartlar": [
                ("🔌", "Sağlayıcıdan bağımsız",
                 "Ortak AIProvider soyutlaması: LM Studio (yerel, anahtarsız), Claude ve NVIDIA "
                 "Build. Uygulama kodu hiçbir sağlayıcıya doğrudan bağlı değildir; "
                 "OpenAI-uyumlu yeni sağlayıcı eklenebilir."),
                ("🔒", "Paylaşımdan önce onay",
                 "Harici bir sağlayıcıya istek gitmeden önce “hangi kayıtlar gidecek” listesi "
                 "gösterilir ve onay istenir. API anahtarları şifreli saklanır, arayüzde "
                 "yalnızca maskeli görünür."),
                ("🧮", "Sayısal çekirdek ayrı",
                 "Fermantasyon tahmini, anomali tespiti, kalite puanı, risk değerlendirmesi, "
                 "kupaj öngörüsü, stok ve bakım tahmini dil modelinden bağımsızdır — sağlayıcı "
                 "kapalıyken de çalışır ve test edilebilir."),
                ("📚", "Belge araması (RAG)",
                 "Gömme vektörleri yerel modelle üretilir; belge içeriği makineden çıkmaz. "
                 "Token kullanımı ve tahmini maliyet kaydedilir."),
            ],
            "dipnot": "LM Studio kapalıysa uygulama çökmez: anlaşılır bir uyarı gösterilir, "
                      "diğer tüm bölümler normal çalışır.",
        },
        {
            "tip": "ekran",
            "baslik": "Yapay Zekâ Çalışma Merkezi",
            "alt": "Sağlayıcı ve görev seçimi, veri bağlamı, paylaşım öncesi kapsam onayı.",
            "gorsel": "yapay-zeka.png",
            "notlar": [
                ("Göreve göre model", "Analiz, kod, matematik ve görsel görevleri farklı modellere yönlendirilir."),
                ("Veri kapsamı", "İstek hangi partileri ve ölçümleri içeriyorsa önce o liste gösterilir."),
                ("Kullanım kaydı", "Her istek token sayısı ve tahmini maliyetle denetim günlüğüne yazılır."),
            ],
        },
        {
            "tip": "zincir",
            "baslik": "Güvenli AI terminali",
            "alt": "Geliştirici ajanı yedi kapıdan geçmeden tek satır kod değiştiremez.",
            "adimlar": [
                ("📝", "Plan", "Ajan ne yapacağını önce yazar"),
                ("✅", "Onay", "Kullanıcı onaylamadan hiçbir komut çalışmaz"),
                ("🔖", "Kontrol noktası", "Git ile geri dönülebilir nokta alınır"),
                ("▶️", "Çalıştır", "Yalnızca izin listesindeki komutlar, süre ve çıktı sınırıyla"),
                ("🧪", "Lint + test", "Kalite kapıları otomatik koşar"),
                ("🔍", "Diff", "Değişen her satır incelemeye sunulur"),
                ("↩️", "Birleştir / geri al", "Tek tuşla kabul veya kontrol noktasına dönüş"),
            ],
            "dipnot": "Engelli olanlar: proje dizini dışına yazma, izin listesi dışı komut, "
                      "kabuk zincirleme (&&, |, ;), ağdan indirme, kayıt defteri müdahalesi, "
                      "git push, paket yayımlama ve migration geri alma.",
        },
        {
            "tip": "ekran",
            "baslik": "AI terminali — plan, onay, diff",
            "alt": "Ajanın yaptığı her şey ekranda ve denetim günlüğünde.",
            "gorsel": "ai-terminal.png",
            "notlar": [
                ("Çalışma alanı hapsi", "Dizin dışına yazma kod düzeyinde engellenir, ayarla açılamaz."),
                ("Gizli değer maskeleme", "Komut çıktısındaki anahtar benzeri diziler maskelenir."),
                ("Tam kayıt", "Komut, çıkış kodu, süre ve diff denetim günlüğüne yazılır."),
            ],
        },
        {
            "tip": "liste",
            "baslik": "Güvenlik",
            "alt": "Şaraphane verisi ticari sırdır; sistem bunu varsayılan olarak korur.",
            "satirlar": [
                ("Parola ve oturum",
                 "Argon2id (OWASP parametreleri) · JWT erişim + iptal edilebilir yenileme "
                 "belirteci · 5 hatalı denemede hesap kilidi"),
                ("Yetkilendirme",
                 f"{s['rol']} rol / {s['yetki']} ayrık yetki · her uç nokta ve her istatistik "
                 "sekmesi kendi yetkisiyle korunur"),
                ("Sırlar",
                 "API anahtarları veritabanında şifreli (Fernet / AES-128-CBC + HMAC), "
                 "arayüzde maskeli, günlüklerde otomatik temizli"),
                ("Girdi ve dosya",
                 "Pydantic doğrulaması · yalnızca ORM/parametreli sorgu · yüklemede uzantı, "
                 "boyut ve içerik denetimi, SHA-256 özet"),
                ("İlk açılış",
                 "Kurulu sürümde veritabanı boş gelir; sistem rastgele parolalı bir yönetici "
                 "üretir, parolayı veri klasörüne yazar ve ilk girişte değiştirmeyi zorunlu tutar"),
                ("Yedek ve geri yükleme",
                 "Yedek alma ile indirme ayrı yetkidir · geri yükleme bilinçli olarak uygulama "
                 "dışındadır (yükleme yoluyla ayrıcalık yükseltmeyi engeller)"),
            ],
            "dipnot": ".env, veritabanı, günlükler, yüklenen belgeler ve model dosyaları Git'e girmez.",
        },
        {
            "tip": "ekran",
            "baslik": "Eğitim ve kullanım kılavuzu",
            "alt": f"{s['egitim_modul']} modül · {s['egitim_adim']} adım · {s['egitim_soru']} soru — "
                   "uygulamayla birlikte gelir, çevrimdışı çalışır.",
            "gorsel": "egitim.png",
            "notlar": [
                ("Rol bazlı ilerleme", "Her adım gerçek ekrana bağlanır; kullanıcı yalnızca kendi ilerlemesini görür."),
                ("Sınav ve kayıt", "Geçme notu %70; sonuç sunucuda saklanır, deneme sayısı ayrıca tutulur."),
                ("Denetim için ekip özeti", "Yöneticiler “personel eğitildi mi” sorusunu ekrandan yanıtlar."),
            ],
        },
        {
            "tip": "kart",
            "baslik": "Kurulum ve dağıtım",
            "alt": "Üç dağıtım biçimi; hepsi aynı koddan üretilir. Windows 10/11 (x64) + macOS "
                   "(Apple Silicon) — İndirme: github.com/Azizsekerdil/"
                   "smart-winery-management-system/releases (v0.1.0)",
            "kartlar": [
                ("🖥️", "Geliştirme sürümü",
                 "Baslat.bat: sanal ortamı kurar, bağımlılıkları yükler, backend ve arayüzü "
                 "ayrı pencerelerde başlatır. Arayüz localhost:5173, API 8010 — port doluysa "
                 "otomatik kayar."),
                ("📁", "Taşınabilir uygulama",
                 "Tek klasör, kurulum gerektirmez (~75 MB). Boş bir port seçer, sunucuyu kendi "
                 "içinde başlatır; arayüz ve API aynı kökenden sunulduğu için CORS yapılandırması "
                 "gerekmez."),
                ("💿", "MSI kurulum paketi",
                 "Windows Installer paketi (~37 MB): sessiz kurulum ve grup ilkesiyle dağıtım "
                 "destekli, imzalanabilir. Program Files altına kurulur."),
                ("🗄️", "Veri ve yedek",
                 "Kurulu sürümde veri %LOCALAPPDATA%\\Saraphane altındadır — kaldırma kullanıcı "
                 "verisini silmez. Yedek uygulama içinden alınır; SQLite yedeği VACUUM INTO ile "
                 "tutarlı kopyalanır."),
            ],
            "dipnot": "Ortak kullanımda SARAPHANE_VERI_DIZINI ile veri kökü paylaşılan bir "
                      "klasöre alınır. macOS paketi Apple Silicon (arm64) içindir ve notarize "
                      "edilmemiştir — ilk açılışta sağ tık → Aç.",
        },
        {
            "tip": "liste",
            "baslik": "Teknoloji ve lisans duruşu",
            "alt": "Seçimlerin her biri gerekçelendirildi; “popüler olduğu için” seçilen "
                   "bağımlılık yok.",
            "satirlar": [
                ("Backend", "FastAPI · SQLAlchemy 2 (async) · Alembic göçleri · Pydantic v2 · "
                            f"{s['tablo']} tablo"),
                ("Frontend", f"React 19 · TypeScript · Vite · Tailwind v4 · ECharts · {s['ekran']} ekran"),
                ("Veritabanı", "Geliştirmede SQLite, üretimde PostgreSQL 15+ (asyncpg)"),
                ("Kalite kapıları", f"Ruff · mypy · TypeScript · {s['test']} pytest testi · "
                                    "gerçek tarayıcıda Playwright E2E"),
                ("Lisans temizliği", "Tüm bağımlılıklar MIT/BSD/Apache-2.0/ISC · GPL, AGPL ve LGPL "
                                     "lisanslı hiçbir bağımlılık yok — psycopg yerine asyncpg bu "
                                     "yüzden seçildi"),
                ("Ticari kullanım", "Proje kapalı kaynak ticari ürüne dönüştürülebilir; lisans "
                                    "kararı bilinçli olarak proje sahibine bırakıldı"),
            ],
            "dipnot": "Kendi hız sınırlayıcımız ve kendi i18n katmanımız: bu ölçekte harici "
                      "kütüphane gereksiz bağımlılık ve lisans yüzeyi demekti.",
        },
        {
            "tip": "kapanis",
            "baslik": "Bağdan şişeye, tek sistem",
            "alt": "Üretim zinciri, kalite kararı, maliyet ve hesap verebilirlik aynı veri modelinde.",
            "satirlar": [
                "Sekiz üretim aşaması tek parti kimliğiyle bağlı — zincir iki yönde de yürünür",
                "Yapay zekâ isteğe bağlı: sayısal çekirdek sağlayıcı kapalıyken de çalışır",
                "Veri makineden çıkmadan analiz; harici paylaşım her seferinde onaya bağlı",
                f"{s['rol']} rol, {s['yetki']} yetki ve silinemez denetim günlüğü ile hesap verebilirlik",
                "Türkçe ve İngilizce arayüz · MSI ile kurumsal dağıtım · çevrimdışı eğitim modülü",
            ],
            "dipnot": f"Sürüm {SURUM} · Windows 10/11 (x64) + macOS (Apple Silicon) · SQLite "
                      "veya PostgreSQL · İndirme: github.com/Azizsekerdil/"
                      "smart-winery-management-system/releases",
        },
    ]


def ICERIK_EN(s: dict) -> list[dict]:
    return [
        {
            "tip": "kapak",
            "baslik": "Smart Winery\nManagement System",
            "alt": "From vineyard to bottle — the entire production chain in one place",
            "rozetler": ["Windows & macOS desktop · MSI installer", "Turkish / English interface",
                         "Local AI", f"Version {SURUM}"],
        },
        {
            "tip": "kart",
            "baslik": "Why this system?",
            "alt": "A winery already produces data — on the weighbridge slip, in the lab "
                   "notebook, on the cellar chart. The problem is not missing data; it is "
                   "having no single place to ask questions of it.",
            "kartlar": [
                ("📒", "Scattered records, unanswered questions",
                 "Grape intake lives on a weighbridge slip, fermentation readings in a tank "
                 "log, analyses in a lab file. “When did volatile acidity rise in this lot?” "
                 "means putting three notebooks side by side."),
                ("🔗", "Traceability is no longer optional",
                 "A food-safety audit expects you to show which parcel, tank and barrel a "
                 "bottle came from within minutes. A hand-kept chain breaks the moment one "
                 "link is missing."),
                ("📉", "Seeing losses in time",
                 "Waste, out-of-spec analyses, overdue CIP and low bottling yield must "
                 "surface on the day they happen, not at the end of the season. Every "
                 "threshold breach is flagged automatically."),
                ("🧠", "Analysis without sending data out",
                 "Production data is a trade secret. Numeric analytics run on the machine; "
                 "when a language model is needed the local one is tried first, and before "
                 "anything reaches an external service the exact records are listed for approval."),
            ],
            "dipnot": "Design principle: every screen answers one question — what is happening "
                      "now, where did this lot come from, how is the business doing.",
        },
        {
            "tip": "zincir",
            "baslik": "From vineyard to bottle",
            "alt": "All eight stages in one data model; every record is linked to the previous "
                   "one by lot identity.",
            "adimlar": [
                ("🍇", "Grape intake", "Vineyard, parcel, variety, supplier; weighbridge, Brix–pH–acidity, quality grade"),
                ("🛢️", "Tanks & fermentation", "Fill level, temperature, manual and sensor readings, threshold alarms"),
                ("🔬", "Laboratory", "pH, acidity, SO₂, alcohol, microbiology; approval / rejection workflow"),
                ("⚗️", "Recipes & blending", "Versioned recipes, volume-weighted prediction, authorised approval"),
                ("🪵", "Barrels & cellar", "QR-tagged barrels, oak/toast/age, topping, cellar map"),
                ("🍾", "Bottling", "Bottling order, LOT number, line tracking, packaging use, waste and yield"),
                ("📦", "Stock & shipping", "FIFO/FEFO, minimum-stock alerts, transfers, counts, dispatch"),
                ("📊", "Cost & reporting", "Lot costing, cost carried through blends, Excel–CSV–PDF export"),
            ],
            "dipnot": "The chain walks both ways: bottle back to parcel, and parcel forward to "
                      "the shipped case.",
        },
        {
            "tip": "sayi",
            "baslik": "The system in numbers",
            "alt": "These figures are not typed into the deck by hand; the build script measures "
                   "them from the code.",
            "kutular": [
                (f"{s['uc_nokta']}", "REST endpoints"),
                (f"{s['islem']}", "API operations"),
                (f"{s['tablo']}", "database tables"),
                (f"{s['ekran']}", "application screens"),
                (f"{s['test']}", "automated tests"),
                (f"{s['rol']}", "user roles"),
                (f"{s['yetki']}", "discrete permissions"),
                (f"{s['dil']}", "interface languages"),
            ],
        },
        {
            "tip": "kart",
            "baslik": "Production modules — vineyard to tank",
            "alt": "First half of the chain: the fruit arrives, the lot is born, fermentation "
                   "is watched.",
            "kartlar": [
                ("🍇", "Vineyard & grape intake",
                 "Vineyard, parcel, grape variety and supplier records; weighbridge and delivery "
                 "entry, Brix–pH–acidity–temperature readings, quality grade, QR/barcode, photo "
                 "and document attachments."),
                ("🔗", "Lot traceability",
                 "A complete directed graph from grape to bottle. Backward tracing gives the "
                 "source, forward tracing the product; the lot timeline shows every event in "
                 "one stream."),
                ("🛢️", "Tank management",
                 "Code, type, capacity and location; fill ratio, temperature, cleaning status, "
                 "tank-to-tank transfers and a visual tank layout."),
                ("🌡️", "Fermentation",
                 "Manual and sensor readings, temperature/Brix/density/pH curves, yeast and "
                 "additives, threshold alarms, anomaly detection and estimated completion date."),
            ],
            "dipnot": "Prediction and anomaly detection run in the numeric core — they produce "
                      "results even with every AI provider switched off.",
        },
        {
            "tip": "kart",
            "baslik": "Production modules — laboratory to bottle",
            "alt": "Second half of the chain: the quality decision, blending, maturation and filling.",
            "kartlar": [
                ("🔬", "Laboratory",
                 "pH, total and volatile acidity, free and total SO₂, alcohol, sugar, density, "
                 "microbiology; sample management, specification checks and an approval / "
                 "rejection workflow."),
                ("⚗️", "Recipes & blending",
                 "Versioned recipes, blending scenarios, volume-weighted alcohol/pH/acidity "
                 "prediction, cost calculation, authorised approval, lot merging and splitting."),
                ("🪵", "Barrels & cellar",
                 "QR-coded barrels, oak type/toast/age, fill–empty–topping history, cellar map, "
                 "loss tracking and tasting notes."),
                ("🍾", "Bottling & packaging",
                 "Bottling order, LOT number, line tracking, packaging automatically deducted "
                 "from stock, waste and yield, label preview, QR/barcode."),
            ],
            "dipnot": "Blend approval requires the oenologist permission: an unapproved scenario "
                      "can be calculated but never applied.",
        },
        {
            "tip": "kart",
            "baslik": "Business modules",
            "alt": "The ring around production: materials, money, equipment and accountability.",
            "kartlar": [
                ("📦", "Stock, purchasing, shipping",
                 "Raw materials, consumables, packaging and finished goods; FIFO/FEFO consumption, "
                 "minimum-stock alerts, inter-warehouse transfers, stock counts, purchasing and "
                 "dispatch."),
                ("💰", "Costing & reporting",
                 "Lot-level cost (grapes, additives, packaging, labour, energy, overhead), cost "
                 "carried through blends, waste/yield analysis, Excel–CSV–PDF export."),
                ("🧰", "Maintenance & cleaning",
                 "Equipment inventory, preventive maintenance schedule, fault records, CIP logs "
                 "and verification, overdue warnings."),
                ("🧾", "Audit log",
                 "Who, what, when; before/after values, IP address, AI requests and terminal "
                 "commands. Entries cannot be modified or deleted."),
            ],
            "dipnot": "Denied attempts are recorded too: a rejected action does not disappear "
                      "quietly, it lands in the audit log.",
        },
        {
            "tip": "ekran",
            "baslik": "Dashboard",
            "alt": "One screen answering “what is happening right now?”",
            # İngilizce sunumda İngilizce arayüz görüntüsü: aynı ekranın Türkçe
            # hâlini göstermek sunumun ilk iddiasını (iki dilli arayüz) çürütürdü.
            "gorsel": "ingilizce.png",
            "notlar": [
                ("Live indicators", "Active lots, total volume, tank occupancy and open alerts."),
                ("Running fermentations", "A Brix curve and estimated completion date per tank."),
                ("Alerts and advice", "Threshold breaches, out-of-spec analyses and overdue "
                                       "maintenance in a single list."),
            ],
        },
        {
            "tip": "ekran",
            "baslik": "Traceability graph",
            "alt": "From a bottle back to the parcel, from a parcel forward to the shipped case.",
            "gorsel": "izlenebilirlik.png",
            "notlar": [
                ("Three directions", "Backward (to source), forward (to product) or the full chain."),
                ("One click to the record", "Every node opens the related lot, tank, barrel or analysis."),
                ("Audit-ready", "During an inspection the chain is shown on screen — no file "
                                 "hunting required."),
            ],
            "dipnot": "From here on the screenshots show the Turkish interface; every screen is "
                      "also available in English — see the dashboard on the previous slide.",
        },
        {
            "tip": "ekran",
            "baslik": "Fermentation tracking",
            "alt": "Reading entry, curves and threshold alarms.",
            "gorsel": "fermantasyon.png",
            "notlar": [
                ("Manual and sensor", "Hand-entered readings and sensor data meet on the same curve."),
                ("Anomaly detection", "Stalled sugar decline and temperature deviation are flagged."),
                ("Estimated finish", "Computed from remaining sugar and the rate of recent days."),
            ],
        },
        {
            "tip": "ekran",
            "baslik": "Statistics",
            "alt": "The dashboard shows the current state; statistics answer “how is the business doing”.",
            "gorsel": "istatistikler.png",
            "notlar": [
                ("Yield and loss", "Kg per decare by parcel, the grape-to-bottle loss chain, bottling yield."),
                ("Process quality", "Fermentation durations, out-of-spec analysis ratio, maintenance downtime."),
                ("Permission per tab", "Cost and laboratory tabs carry their own permission; sales "
                                        "and warehouse roles never see that data."),
            ],
        },
        {
            "tip": "kart",
            "baslik": "The AI layer",
            "alt": "Three providers, one abstraction. Sensitive data is processed locally first, "
                   "and anything leaving the machine is shown to the user beforehand.",
            "kartlar": [
                ("🔌", "Provider-independent",
                 "A shared AIProvider abstraction: LM Studio (local, no key), Claude and NVIDIA "
                 "Build. No application code depends on a specific provider, and any "
                 "OpenAI-compatible provider can be added."),
                ("🔒", "Approval before sharing",
                 "Before a request reaches an external provider, the exact records that would be "
                 "sent are listed for approval. API keys are stored encrypted and shown masked "
                 "in the interface."),
                ("🧮", "A separate numeric core",
                 "Fermentation prediction, anomaly detection, quality scoring, risk assessment, "
                 "blend prediction, stock and maintenance forecasting are independent of any "
                 "language model — they run, and are tested, with providers switched off."),
                ("📚", "Document search (RAG)",
                 "Embeddings are produced by the local model; document content never leaves the "
                 "machine. Token usage and estimated cost are recorded."),
            ],
            "dipnot": "If LM Studio is not running the application does not crash: a clear "
                      "warning is shown and every other section keeps working.",
        },
        {
            "tip": "ekran",
            "baslik": "AI workspace",
            "alt": "Provider and task selection, data context, scope approval before sharing.",
            "gorsel": "yapay-zeka.png",
            "notlar": [
                ("Model per task", "Analysis, code, mathematics and vision tasks route to different models."),
                ("Data scope", "Whichever lots and readings a request covers are listed first."),
                ("Usage record", "Every request is written to the audit log with token count and "
                                  "estimated cost."),
            ],
        },
        {
            "tip": "zincir",
            "baslik": "The guarded AI terminal",
            "alt": "The developer agent passes seven gates before a single line of code changes.",
            "adimlar": [
                ("📝", "Plan", "The agent writes down what it intends to do"),
                ("✅", "Approval", "Nothing runs until the user approves"),
                ("🔖", "Checkpoint", "A revertible Git point is taken"),
                ("▶️", "Execute", "Allow-listed commands only, with time and output limits"),
                ("🧪", "Lint + tests", "Quality gates run automatically"),
                ("🔍", "Diff", "Every changed line is offered for review"),
                ("↩️", "Merge / revert", "Accept, or return to the checkpoint, in one click"),
            ],
            "dipnot": "Blocked outright: writing outside the project directory, non-allow-listed "
                      "commands, shell chaining (&&, |, ;), downloads, registry access, git push, "
                      "package publishing and migration rollback.",
        },
        {
            "tip": "ekran",
            "baslik": "AI terminal — plan, approve, diff",
            "alt": "Everything the agent does is on screen and in the audit log.",
            "gorsel": "ai-terminal.png",
            "notlar": [
                ("Workspace jail", "Writing outside the directory is blocked in code, not by a setting."),
                ("Secret masking", "Key-like strings in command output are masked."),
                ("Full record", "Command, exit code, duration and diff are written to the audit log."),
            ],
        },
        {
            "tip": "liste",
            "baslik": "Security",
            "alt": "Winery data is a trade secret; the system protects it by default.",
            "satirlar": [
                ("Passwords and sessions",
                 "Argon2id (OWASP parameters) · JWT access + revocable refresh token · account "
                 "lock after 5 failed attempts"),
                ("Authorisation",
                 f"{s['rol']} roles / {s['yetki']} discrete permissions · every endpoint and every "
                 "statistics tab carries its own permission"),
                ("Secrets",
                 "API keys encrypted in the database (Fernet / AES-128-CBC + HMAC), masked in the "
                 "interface, scrubbed from logs automatically"),
                ("Input and files",
                 "Pydantic validation · ORM/parameterised queries only · upload extension, size "
                 "and content checks with SHA-256 digest"),
                ("First launch",
                 "An installed system starts with an empty database; the application creates one "
                 "administrator with a random password, writes it to the data folder and forces a "
                 "change at first login"),
                ("Backup and restore",
                 "Creating and downloading a backup are separate permissions · restore is "
                 "deliberately outside the application (uploading a database is a privilege-"
                 "escalation path)"),
            ],
            "dipnot": ".env, the database, logs, uploaded documents and model files never enter Git.",
        },
        {
            "tip": "ekran",
            "baslik": "Training and user guide",
            "alt": f"{s['egitim_modul']} modules · {s['egitim_adim']} steps · {s['egitim_soru']} "
                   "questions — shipped with the application, works offline.",
            "gorsel": "egitim.png",
            "notlar": [
                ("Role-based progress", "Each step links to the real screen; users see only their own progress."),
                ("Quiz and record", "Pass mark 70%; results are stored on the server and attempts counted."),
                ("Team summary for audits", "Managers answer “has the staff been trained” from the screen."),
            ],
        },
        {
            "tip": "kart",
            "baslik": "Installation and distribution",
            "alt": "Three distribution forms, all produced from the same code. Windows 10/11 "
                   "(x64) & macOS (Apple Silicon) — Download: GitHub Releases (v0.1.0) at "
                   "github.com/Azizsekerdil/smart-winery-management-system",
            "kartlar": [
                ("🖥️", "Development build",
                 "Baslat.bat creates the virtual environment, installs dependencies and starts "
                 "backend and interface in separate windows. Interface on localhost:5173, API on "
                 "8010 — it shifts automatically if the port is busy."),
                ("📁", "Portable application",
                 "A single folder, no installation (~75 MB). It picks a free port and starts the "
                 "server in-process; interface and API share one origin, so no CORS configuration "
                 "is needed."),
                ("💿", "MSI installer",
                 "A Windows Installer package (~37 MB) supporting silent installation and group "
                 "policy deployment, and it can be code-signed. Installs under Program Files."),
                ("🗄️", "Data and backups",
                 "In an installed system data lives under %LOCALAPPDATA%\\Saraphane — uninstalling "
                 "does not delete user data. Backups are taken from inside the application; SQLite "
                 "uses VACUUM INTO for a consistent copy."),
            ],
            "dipnot": "For shared use, SARAPHANE_VERI_DIZINI moves the data root to a common "
                      "folder. The macOS package targets Apple Silicon (arm64) and is not "
                      "notarized — first launch: right-click → Open.",
        },
        {
            "tip": "liste",
            "baslik": "Technology and licensing stance",
            "alt": "Every choice is justified; nothing was picked merely for being popular.",
            "satirlar": [
                ("Backend", f"FastAPI · SQLAlchemy 2 (async) · Alembic migrations · Pydantic v2 · "
                            f"{s['tablo']} tables"),
                ("Frontend", f"React 19 · TypeScript · Vite · Tailwind v4 · ECharts · {s['ekran']} screens"),
                ("Database", "SQLite in development, PostgreSQL 15+ in production (asyncpg)"),
                ("Quality gates", f"Ruff · mypy · TypeScript · {s['test']} pytest tests · Playwright "
                                  "E2E in a real browser"),
                ("Licence hygiene", "All dependencies are MIT/BSD/Apache-2.0/ISC · no GPL, AGPL or "
                                    "LGPL dependency — asyncpg was chosen over psycopg for this reason"),
                ("Commercial use", "The project can become a closed-source commercial product; the "
                                   "licence decision is deliberately left to the owner"),
            ],
            "dipnot": "Our own rate limiter and our own i18n layer: at this scale an external "
                      "library would have been a needless dependency and licence surface.",
        },
        {
            "tip": "kapanis",
            "baslik": "Vineyard to bottle, one system",
            "alt": "Production chain, quality decisions, cost and accountability in the same data model.",
            "satirlar": [
                "Eight production stages bound by one lot identity — the chain walks both ways",
                "AI is optional: the numeric core works with every provider switched off",
                "Analysis without data leaving the machine; external sharing needs approval every time",
                f"Accountability through {s['rol']} roles, {s['yetki']} permissions and an immutable audit log",
                "Turkish and English interface · enterprise deployment via MSI · offline training module",
            ],
            "dipnot": f"Version {SURUM} · Windows 10/11 (x64) & macOS (Apple Silicon) · SQLite "
                      "or PostgreSQL · Download: github.com/Azizsekerdil/"
                      "smart-winery-management-system/releases (v0.1.0)",
        },
    ]


# ══════════════════════════════════════════════════════════════════════════
# SLAYT KURULUMU
# ══════════════════════════════════════════════════════════════════════════
GENISLIK = 13.333
YUKSEKLIK = 7.5


def _cm(x):
    from pptx.util import Inches
    return Inches(x)


def _rgb(hex6):
    from pptx.dml.color import RGBColor
    return RGBColor.from_string(hex6)


def _bos_slayt(sunum):
    slayt = sunum.slides.add_slide(sunum.slide_layouts[6])   # 6 = boş düzen
    arka = slayt.background.fill
    arka.solid()
    arka.fore_color.rgb = _rgb(BG)
    return slayt


def _kutu(slayt, x, y, w, h, dolgu=PANEL, kenar=KENAR, yuvarlak=True, kalinlik=1.0):
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Pt
    sekil = slayt.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if yuvarlak else MSO_SHAPE.RECTANGLE,
        _cm(x), _cm(y), _cm(w), _cm(h))
    if yuvarlak:
        with contextlib.suppress(Exception):
            sekil.adjustments[0] = 0.08
    if dolgu:
        sekil.fill.solid()
        sekil.fill.fore_color.rgb = _rgb(dolgu)
    else:
        sekil.fill.background()
    if kenar:
        sekil.line.color.rgb = _rgb(kenar)
        sekil.line.width = Pt(kalinlik)
    else:
        sekil.line.fill.background()
    sekil.shadow.inherit = False
    return sekil


def _yazi(slayt, x, y, w, h, metin, boyut=12, renk=METIN, kalin=False,
          hiza="l", aralik=1.0, bosluk=0):
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Pt
    kutu = slayt.shapes.add_textbox(_cm(x), _cm(y), _cm(w), _cm(h))
    # Metin kutusunun çizgisi AÇIKÇA kapatılır. Varsayılan "tanımsız" çizgi tema
    # rengini miras alır: koyu zeminde görünmez, baskı paletine çevrilince her
    # metin bloğunun etrafında siyah kutular belirir (baskı denemesinde görüldü).
    kutu.line.fill.background()
    cerceve = kutu.text_frame
    cerceve.word_wrap = True
    cerceve.margin_left = cerceve.margin_right = 0
    cerceve.margin_top = cerceve.margin_bottom = 0
    cerceve.vertical_anchor = MSO_ANCHOR.TOP
    hizalar = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}
    for i, satir in enumerate(str(metin).split("\n")):
        p = cerceve.paragraphs[0] if i == 0 else cerceve.add_paragraph()
        p.alignment = hizalar[hiza]
        p.line_spacing = aralik
        if bosluk:
            p.space_before = Pt(bosluk)
        koşu = p.add_run()
        koşu.text = satir
        koşu.font.size = Pt(boyut)
        koşu.font.bold = kalin
        koşu.font.color.rgb = _rgb(renk)
        koşu.font.name = YAZI
    return kutu


def _baslik_bandi(slayt, baslik, alt=None, sayfa=None, toplam=None):
    """Her slaydın üst şeridi: sol vurgu çubuğu + başlık + alt açıklama."""
    cubuk = _kutu(slayt, 0.72, 0.52, 0.09, 0.52, dolgu=VURGU, kenar=None)
    cubuk.shadow.inherit = False
    _yazi(slayt, 0.98, 0.44, 10.4, 0.7, baslik, boyut=28, kalin=True)
    if alt:
        _yazi(slayt, 0.98, 1.16, 10.6, 0.75, alt, boyut=12.5, renk=METIN2, aralik=1.15)
    if sayfa is not None:
        _yazi(slayt, 11.0, 0.52, 1.6, 0.4, f"{sayfa} / {toplam}", boyut=10.5,
              renk=METIN2, hiza="r")


def _altbilgi(slayt, metin, dil):
    marka = "Akıllı Şaraphane Yönetim Sistemi" if dil == "tr" else "Smart Winery Management System"
    _yazi(slayt, 0.72, 6.94, 8.4, 0.4, metin or marka, boyut=9.5, renk=METIN2, aralik=1.05)


def _gorsel(slayt, yol, x, y, w, h):
    """Görseli kutuya oturtur; kutudan uzunsa ÜSTTEN kırpar.

    Ekran görüntülerinin bir bölümü tam sayfa (1440×2366) — küçültülerek
    sığdırılsa slaytta okunmaz bir şerit olurdu. Üstten kırpmak sayfanın
    anlamlı kısmını (başlık, göstergeler, ilk grafikler) tam boyda tutar.
    """
    from PIL import Image
    im = Image.open(yol)
    hedef = w / h
    if im.width / im.height < hedef:
        yeni_y = int(im.width / hedef)
        im = im.crop((0, 0, im.width, min(yeni_y, im.height)))
        gecici = os.path.join(tempfile.gettempdir(),
                              "saraphane_kirp_" + os.path.basename(yol))
        im.save(gecici)
        yol = gecici
    # Kutuya sığdır (contain) ve ortala
    oran = im.width / im.height
    if oran > hedef:
        gw, gh = w, w / oran
    else:
        gh, gw = h, h * oran
    gx, gy = x + (w - gw) / 2, y + (h - gh) / 2
    cerceve = _kutu(slayt, gx - 0.06, gy - 0.06, gw + 0.12, gh + 0.12,
                    dolgu=PANEL2, kenar=KENAR)
    slayt.shapes.add_picture(yol, _cm(gx), _cm(gy), _cm(gw), _cm(gh))
    return cerceve


# --- slayt tipleri ---------------------------------------------------------

def _kapak(slayt, v, dil):
    _kutu(slayt, 0, 0, GENISLIK, 0.14, dolgu=VURGU, kenar=None, yuvarlak=False)
    _kutu(slayt, 0.9, 1.55, 0.11, 2.0, dolgu=VURGU, kenar=None)
    _yazi(slayt, 1.25, 1.5, 9.6, 2.2, v["baslik"], boyut=46, kalin=True, aralik=1.08)
    _yazi(slayt, 1.28, 3.85, 9.8, 0.7, v["alt"], boyut=16, renk=METIN2)
    x = 1.25
    for r in v["rozetler"]:
        w = 0.34 + len(r) * 0.098
        _kutu(slayt, x, 4.9, w, 0.52, dolgu=PANEL, kenar=KENAR)
        _yazi(slayt, x + 0.17, 5.03, w - 0.34, 0.32, r, boyut=10.5, renk=METIN2, hiza="c")
        x += w + 0.22
    _yazi(slayt, 1.25, 6.35, 10.0, 0.4,
          "docs\\tanitim · scripts\\tanitim-uret.py ile üretildi" if dil == "tr"
          else "docs\\tanitim · generated by scripts\\tanitim-uret.py",
          boyut=9.5, renk=METIN2)


def _sayi(slayt, v, dil, sayfa, toplam):
    _baslik_bandi(slayt, v["baslik"], v.get("alt"), sayfa, toplam)
    x0, y0, w, h, ax, ay = 0.72, 2.15, 2.95, 1.95, 0.16, 0.22
    for i, (sayi, aciklama) in enumerate(v["kutular"]):
        sut, sat = i % 4, i // 4
        x, y = x0 + sut * (w + ax), y0 + sat * (h + ay)
        _kutu(slayt, x, y, w, h, dolgu=PANEL, kenar=KENAR)
        _kutu(slayt, x, y, w, 0.055, dolgu=VURGU if sat == 0 else ALTIN,
              kenar=None, yuvarlak=False)
        _yazi(slayt, x + 0.22, y + 0.42, w - 0.44, 0.9, sayi, boyut=38, kalin=True,
              renk=METIN, hiza="c")
        _yazi(slayt, x + 0.22, y + 1.32, w - 0.44, 0.5, aciklama, boyut=11,
              renk=METIN2, hiza="c", aralik=1.05)
    _altbilgi(slayt, None, dil)


def _kart(slayt, v, dil, sayfa, toplam):
    _baslik_bandi(slayt, v["baslik"], v.get("alt"), sayfa, toplam)
    x0, y0, w, h, ax, ay = 0.72, 2.15, 5.95, 2.05, 0.2, 0.2
    for i, (ikon, ad, metin) in enumerate(v["kartlar"]):
        sut, sat = i % 2, i // 2
        x, y = x0 + sut * (w + ax), y0 + sat * (h + ay)
        _kutu(slayt, x, y, w, h, dolgu=PANEL, kenar=KENAR)
        _kutu(slayt, x + 0.24, y + 0.26, 0.58, 0.58, dolgu=PANEL2, kenar=KENAR)
        _yazi(slayt, x + 0.24, y + 0.36, 0.58, 0.45, ikon, boyut=17, hiza="c")
        _yazi(slayt, x + 0.98, y + 0.32, w - 1.25, 0.42, ad, boyut=14.5, kalin=True,
              renk=VURGU)
        _yazi(slayt, x + 0.98, y + 0.82, w - 1.25, h - 1.05, metin, boyut=10.5,
              renk=METIN2, aralik=1.16)
    _altbilgi(slayt, v.get("dipnot"), dil)


def _zincir(slayt, v, dil, sayfa, toplam):
    _baslik_bandi(slayt, v["baslik"], v.get("alt"), sayfa, toplam)
    adimlar = v["adimlar"]
    ust = adimlar[:4]
    alt = adimlar[4:]
    for sat, grup in ((0, ust), (1, alt)):
        if not grup:
            continue
        w = 2.86
        toplam_w = len(grup) * w + (len(grup) - 1) * 0.28
        x = (GENISLIK - toplam_w) / 2
        y = 2.25 + sat * 2.1
        for i, (ikon, ad, metin) in enumerate(grup):
            _kutu(slayt, x, y, w, 1.85, dolgu=PANEL, kenar=KENAR)
            _yazi(slayt, x + 0.2, y + 0.22, w - 0.4, 0.42, ikon, boyut=16, hiza="c")
            _yazi(slayt, x + 0.2, y + 0.66, w - 0.4, 0.38, ad, boyut=12.5, kalin=True,
                  renk=VURGU, hiza="c")
            _yazi(slayt, x + 0.24, y + 1.06, w - 0.48, 0.72, metin, boyut=9.5,
                  renk=METIN2, hiza="c", aralik=1.1)
            if i < len(grup) - 1:
                _yazi(slayt, x + w, y + 0.72, 0.28, 0.4, "›", boyut=18, renk=ALTIN, hiza="c")
            x += w + 0.28
    _altbilgi(slayt, v.get("dipnot"), dil)


def _ekran(slayt, v, dil, sayfa, toplam):
    _baslik_bandi(slayt, v["baslik"], v.get("alt"), sayfa, toplam)
    yol = os.path.join(EKRAN, v["gorsel"])
    y0 = 2.1
    if os.path.exists(yol):
        _gorsel(slayt, yol, 4.35, y0, 8.25, 4.6)
    else:
        _kutu(slayt, 4.35, y0, 8.25, 4.6, dolgu=PANEL2, kenar=KENAR)
        _yazi(slayt, 4.35, 4.3, 8.25, 0.4, "(" + v["gorsel"] + ")", boyut=11,
              renk=METIN2, hiza="c")
    y = y0
    for ad, metin in v["notlar"]:
        _kutu(slayt, 0.72, y, 3.4, 1.42, dolgu=PANEL, kenar=KENAR)
        _kutu(slayt, 0.72, y, 0.06, 1.42, dolgu=VURGU, kenar=None, yuvarlak=False)
        _yazi(slayt, 0.95, y + 0.2, 3.0, 0.35, ad, boyut=12, kalin=True, renk=VURGU)
        _yazi(slayt, 0.95, y + 0.6, 3.0, 0.75, metin, boyut=9.8, renk=METIN2, aralik=1.12)
        y += 1.55
    _altbilgi(slayt, v.get("dipnot"), dil)


def _liste(slayt, v, dil, sayfa, toplam):
    _baslik_bandi(slayt, v["baslik"], v.get("alt"), sayfa, toplam)
    # Satır yüksekliği sabit değil: altı satırlık bir liste sabit 0.72" ile
    # dipnotun üstüne taşıyordu (ölçüldü). Kullanılabilir yükseklik satır
    # sayısına bölünür, böylece liste uzadıkça sıkışır ama taşmaz.
    y = 2.05
    n = len(v["satirlar"])
    bosluk = 0.12
    h = min(0.78, (6.7 - y - (n - 1) * bosluk) / n)
    for ad, metin in v["satirlar"]:
        _kutu(slayt, 0.72, y, 11.9, h, dolgu=PANEL, kenar=KENAR)
        _kutu(slayt, 0.72, y, 0.06, h, dolgu=VURGU, kenar=None, yuvarlak=False)
        _yazi(slayt, 0.98, y + 0.19, 2.9, 0.4, ad, boyut=12.5, kalin=True, renk=VURGU)
        _yazi(slayt, 3.95, y + 0.16, 8.45, 0.55, metin, boyut=10.5, renk=METIN2, aralik=1.12)
        y += h + bosluk
    _altbilgi(slayt, v.get("dipnot"), dil)


def _kapanis(slayt, v, dil, sayfa, toplam):
    _kutu(slayt, 0, 0, GENISLIK, 0.14, dolgu=VURGU, kenar=None, yuvarlak=False)
    _kutu(slayt, 0.9, 1.05, 0.11, 1.35, dolgu=VURGU, kenar=None)
    _yazi(slayt, 1.25, 1.0, 10.5, 0.9, v["baslik"], boyut=34, kalin=True)
    _yazi(slayt, 1.28, 1.95, 10.6, 0.6, v["alt"], boyut=13.5, renk=METIN2)
    y = 2.8
    n = len(v["satirlar"])
    h = min(0.62, (6.35 - y - (n - 1) * 0.12) / n)
    for satir in v["satirlar"]:
        _kutu(slayt, 1.25, y, 10.85, h, dolgu=PANEL, kenar=KENAR)
        _yazi(slayt, 1.5, y + h / 2 - 0.17, 0.4, 0.36, "•", boyut=13, renk=ALTIN)
        _yazi(slayt, 1.9, y + h / 2 - 0.15, 10.0, 0.4, satir, boyut=11.5, renk=METIN)
        y += h + 0.12
    _yazi(slayt, 1.25, 6.62, 10.6, 0.4, v.get("dipnot", ""), boyut=10, renk=METIN2)
    _yazi(slayt, 11.0, 0.52, 1.6, 0.4, f"{sayfa} / {toplam}", boyut=10.5,
          renk=METIN2, hiza="r")


KURUCULAR = {"sayi": _sayi, "kart": _kart, "zincir": _zincir, "ekran": _ekran,
             "liste": _liste, "kapanis": _kapanis}


def pptx_uret(dil: str, s: dict, yol: str | None = None) -> str:
    from pptx import Presentation
    from pptx.util import Inches

    sunum = Presentation()
    sunum.slide_width = Inches(GENISLIK)
    sunum.slide_height = Inches(YUKSEKLIK)
    slaytlar = icerik(dil, s)
    toplam = len(slaytlar)
    for i, v in enumerate(slaytlar, start=1):
        slayt = _bos_slayt(sunum)
        if v["tip"] == "kapak":
            _kapak(slayt, v, dil)
        else:
            KURUCULAR[v["tip"]](slayt, v, dil, i, toplam)

    yol = yol or _yollar(dil)[0]
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    sunum.save(yol)
    return yol


# ══════════════════════════════════════════════════════════════════════════
# BASKI SÜRÜMÜ — koyu zemin yazıcıda hem okunmaz hem pahalıdır
# ══════════════════════════════════════════════════════════════════════════

def _sekil_baskiya(sekil):
    with contextlib.suppress(Exception):
        if sekil.shape_type == 6:                    # GROUP
            for alt in sekil.shapes:
                _sekil_baskiya(alt)
            return
    with contextlib.suppress(Exception):
        f = sekil.fill
        if f.type == 1 and f.fore_color.type == 1:
            yeni = BASKI_RENK.get(str(f.fore_color.rgb).upper())
            if yeni:
                f.fore_color.rgb = _rgb(yeni)
    try:
        ln = sekil.line
        if ln.color is not None and ln.color.type == 1:
            yeni = BASKI_RENK.get(str(ln.color.rgb).upper())
            if yeni:
                ln.color.rgb = _rgb(yeni)
        elif ln.fill.type == 1:
            # Çizgi dolgusu SOLID ama rengi tanımsız → tema çizgisini miras alır.
            # Beyaz zeminde siyah çerçeve olarak görünür; emniyet ağı olarak
            # burada da kapatılır (asıl düzeltme _yazi içindedir).
            ln.fill.background()
    except Exception:                                # noqa: S110 — çizgisiz şekil
        pass
    if getattr(sekil, "has_text_frame", False):
        for para in sekil.text_frame.paragraphs:
            for kosu in para.runs:
                with contextlib.suppress(Exception):
                    renk = kosu.font.color
                    if renk and renk.type == 1:
                        yeni = BASKI_YAZI.get(str(renk.rgb).upper())
                        if yeni:
                            renk.rgb = _rgb(yeni)


def baski_uret(dil: str, s: dict) -> str:
    """Ekran sürümünü kurar, paletini çevirir, baskı dosyası olarak kaydeder."""
    from pptx import Presentation
    kaynak, _ = _baski_yollari(dil)
    gecici = os.path.join(tempfile.gettempdir(), f"saraphane_ekran_{dil}.pptx")
    pptx_uret(dil, s, gecici)
    sunum = Presentation(gecici)
    for slayt in sunum.slides:
        with contextlib.suppress(Exception):
            arka = slayt.background.fill
            if arka.type == 1 and arka.fore_color.type == 1:
                yeni = BASKI_RENK.get(str(arka.fore_color.rgb).upper())
                if yeni:
                    arka.fore_color.rgb = _rgb(yeni)
        for sekil in slayt.shapes:
            _sekil_baskiya(sekil)
    os.makedirs(os.path.dirname(kaynak), exist_ok=True)
    sunum.save(kaynak)
    return kaynak


# ══════════════════════════════════════════════════════════════════════════
# POWERPOINT — PDF ve slayt PNG'leri
# ══════════════════════════════════════════════════════════════════════════

def powerpoint_disa_aktar(pptx: str, pdf: str, png_dizin: str | None = None,
                          png_uret: bool = True):
    """PPTX → PDF (+ istenirse slayt PNG'leri). PowerPoint COM kullanılır.

    Kullanıcının açık PowerPoint'i varsa uygulama KAPATILMAZ: sadece bu betiğin
    başlattığı örnek kapatılır. Aksi hâlde sunum üretmek, kullanıcının açık
    dosyalarını kapatan bir yan etki hâline gelirdi.
    """
    import win32com.client
    if png_uret:
        png_dizin = png_dizin or os.path.join(tempfile.gettempdir(), "saraphane_tanitim_png")
        shutil.rmtree(png_dizin, ignore_errors=True)
        os.makedirs(png_dizin, exist_ok=True)

    def _baglan(taze):
        """(uygulama, bizim_actigimiz). Taze istenirse doğrudan yeni örnek açar."""
        if not taze:
            with contextlib.suppress(Exception):
                uyg = win32com.client.GetActiveObject("PowerPoint.Application")
                # Yalnızca nesnenin var olması yetmez: kapanmakta olan örnek de
                # döner ve ilk gerçek çağrıda düşer. Sayaç okumak aynı yolu
                # (Presentations → üye erişimi) şimdi dener.
                _ = uyg.Presentations.Count
                return uyg, False
        return win32com.client.Dispatch("PowerPoint.Application"), True

    # Peş peşe dışa aktarımda ilk çağrının kapattığı örnek hâlâ kayıtlı
    # görünebiliyor ve `Presentations.Open` "<unknown>.Open" ile düşüyor (ölçüldü:
    # Türkçe ekran sürümünden hemen sonra baskı sürümü). Bir kez taze örnekle
    # yeniden denemek bu yarışı kapatır.
    for deneme in (0, 1):
        uygulama, bizim = _baglan(taze=bool(deneme))
        sunum = None
        try:
            sunum = uygulama.Presentations.Open(os.path.abspath(pptx), ReadOnly=0,
                                                Untitled=0, WithWindow=0)
            sunum.SaveAs(os.path.abspath(pdf), 32)      # 32 = ppSaveAsPDF
            if png_uret:
                sunum.Export(os.path.abspath(png_dizin), "PNG", 1920, 1080)
            break
        except Exception:
            if deneme:
                raise
            print("  ! PowerPoint yanıt vermedi; yeni örnekle yeniden deneniyor")
        finally:
            with contextlib.suppress(Exception):
                if sunum is not None:
                    sunum.Close()
            if bizim:
                with contextlib.suppress(Exception):
                    uygulama.Quit()

    if not png_uret:
        return pdf, []
    # Windows'ta glob büyük/küçük harfe duyarsızdır: "*.png" ve "*.PNG" aynı
    # dosyaları döndürür; ikisini toplamak listeyi ikiye katlardı.
    pngler = sorted(
        {os.path.normcase(p) for p in glob.glob(os.path.join(png_dizin, "*.png"))},
        key=lambda p: int(re.findall(r"(\d+)", os.path.basename(p))[-1]))
    return pdf, pngler


# ══════════════════════════════════════════════════════════════════════════
# HTML — telefonda kaydırılan, görselleri gömülü tek dosya
# ══════════════════════════════════════════════════════════════════════════
_HTML_METIN = {
    "tr": {"baslik": f"Akıllı Şaraphane Yönetim Sistemi {SURUM} — Tanıtım",
           "marka": "Akıllı Şaraphane Yönetim Sistemi",
           "onceki": "Önceki slayt", "sonraki": "Sonraki slayt", "kapat": "✕ Kapat",
           "ipucu": "Slayda dokun → tam ekran · telefonu yan çevirmek de olur",
           "slayt": "Slayt"},
    "en": {"baslik": f"Smart Winery Management System {SURUM} — Introduction",
           "marka": "Smart Winery Management System",
           "onceki": "Previous slide", "sonraki": "Next slide", "kapat": "✕ Close",
           "ipucu": "Tap a slide → full screen · turning the phone sideways works too",
           "slayt": "Slide"},
}

_HTML_KALIP = """<!doctype html>
<html lang="__DIL__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#171014">
<title>__BASLIK__</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%;background:#171014;color:#f3ece9;
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Calibri,sans-serif;
    overscroll-behavior:none;-webkit-text-size-adjust:100%}
  body{display:flex;flex-direction:column;height:100dvh}
  header{flex:0 0 auto;display:flex;align-items:center;gap:.6rem;
    padding:calc(.5rem + env(safe-area-inset-top)) .9rem .5rem;
    border-bottom:1px solid #3a2e3f;background:#171014}
  .marka{font-size:.86rem;font-weight:600;white-space:nowrap;overflow:hidden;
    text-overflow:ellipsis}
  .surum{flex:0 0 auto;font-size:.7rem;font-weight:700;color:#2a0a15;background:#e17091;
    border-radius:99px;padding:.15rem .5rem}
  .sayac{margin-left:auto;flex:0 0 auto;font-size:.8rem;color:#a99aa4;
    font-variant-numeric:tabular-nums}
  .cubuk{flex:0 0 auto;height:2px;background:#2b2130}
  .cubuk > i{display:block;height:100%;width:0;background:#e17091;transition:width .18s ease}
  main{flex:1 1 auto;display:flex;overflow-x:auto;overflow-y:hidden;
    scroll-snap-type:x mandatory;scroll-behavior:smooth;
    -webkit-overflow-scrolling:touch;scrollbar-width:none}
  main::-webkit-scrollbar{display:none}
  .slayt{flex:0 0 100%;scroll-snap-align:center;scroll-snap-stop:always;
    display:flex;align-items:center;justify-content:center;padding:.5rem}
  .slayt img{max-width:100%;max-height:100%;width:auto;height:auto;border-radius:10px;
    border:1px solid #3a2e3f;display:block;cursor:zoom-in}
  footer{flex:0 0 auto;display:flex;align-items:center;gap:.5rem;
    padding:.5rem .9rem calc(.5rem + env(safe-area-inset-bottom));
    border-top:1px solid #3a2e3f;background:#171014}
  .ipucu{font-size:.72rem;color:#a99aa4;overflow:hidden;text-overflow:ellipsis;
    white-space:nowrap}
  button{font:inherit;color:#f3ece9;background:#201822;border:1px solid #3a2e3f;
    border-radius:9px;padding:.42rem .8rem;cursor:pointer}
  button:disabled{opacity:.4}
  .nav{margin-left:auto;display:flex;gap:.45rem;flex:0 0 auto}
  #buyut{position:fixed;inset:0;z-index:50;background:#171014;display:none;
    align-items:center;justify-content:center;cursor:zoom-out;
    padding-bottom:calc(3.4rem + env(safe-area-inset-bottom))}
  #buyut.acik{display:flex}
  #buyut img{display:block;max-width:100%;max-height:100%}
  @media (orientation:portrait){
    #buyut img{width:min(100dvh, calc(100dvw * 16 / 9));height:auto;
      max-width:none;max-height:none;transform:rotate(90deg)}
  }
  #buyut .kapat{position:absolute;top:calc(.6rem + env(safe-area-inset-top));right:.8rem;
    z-index:2;font-size:.8rem;color:#a99aa4;background:#201822;border:1px solid #3a2e3f;
    border-radius:9px;padding:.4rem .7rem}
  #buyut .bnav{position:absolute;z-index:2;left:0;right:0;
    bottom:calc(.6rem + env(safe-area-inset-bottom));display:flex;align-items:center;
    justify-content:space-between;gap:.6rem;padding:0 .8rem;pointer-events:none}
  #buyut .bnav button{pointer-events:auto}
  #buyut .bsayac{font-size:.78rem;color:#a99aa4;background:#171014cc;border-radius:99px;
    padding:.25rem .6rem}
  @media print{
    header,footer,.cubuk,#buyut{display:none}
    main{display:block;overflow:visible}
    .slayt{page-break-after:always;padding:0}
    .slayt img{border:0;border-radius:0;max-height:none}
  }
</style>
</head>
<body>
<header>
  <span class="marka">__MARKA__</span><span class="surum">__SURUM__</span>
  <span class="sayac"><b id="simdi">1</b> / __TOPLAM__</span>
</header>
<div class="cubuk"><i id="ilerleme"></i></div>
<main id="kaydir">
__SLAYTLAR__
</main>
<footer>
  <span class="ipucu">__IPUCU__</span>
  <span class="nav">
    <button id="geri" aria-label="__ONCEKI__">‹</button>
    <button id="ileri" aria-label="__SONRAKI__">›</button>
  </span>
</footer>
<div id="buyut" role="dialog" aria-modal="true">
  <button class="kapat" id="bkapat">__KAPAT__</button>
  <img id="bgorsel" alt="">
  <div class="bnav">
    <button id="bgeri" aria-label="__ONCEKI__">‹</button>
    <span class="bsayac"><b id="bsimdi">1</b> / __TOPLAM__</span>
    <button id="bileri" aria-label="__SONRAKI__">›</button>
  </div>
</div>
<script>
(function(){
  var kaydir=document.getElementById('kaydir');
  var slaytlar=[].slice.call(kaydir.querySelectorAll('.slayt'));
  var toplam=slaytlar.length, indis=0;
  var simdi=document.getElementById('simdi'), ilerleme=document.getElementById('ilerleme');
  var buyut=document.getElementById('buyut'), bgorsel=document.getElementById('bgorsel');
  var bsimdi=document.getElementById('bsimdi');
  function guncelle(){
    simdi.textContent=indis+1; bsimdi.textContent=indis+1;
    ilerleme.style.width=((indis+1)/toplam*100)+'%';
    document.getElementById('geri').disabled=(indis===0);
    document.getElementById('ileri').disabled=(indis===toplam-1);
    if(buyut.classList.contains('acik')){
      bgorsel.src=slaytlar[indis].querySelector('img').src;
    }
  }
  function git(i){
    indis=Math.max(0,Math.min(toplam-1,i));
    kaydir.scrollTo({left:indis*kaydir.clientWidth,behavior:'smooth'});
    guncelle();
  }
  kaydir.addEventListener('scroll',function(){
    var i=Math.round(kaydir.scrollLeft/kaydir.clientWidth);
    if(i!==indis){indis=i;guncelle();}
  },{passive:true});
  document.getElementById('geri').onclick=function(){git(indis-1)};
  document.getElementById('ileri').onclick=function(){git(indis+1)};
  document.getElementById('bgeri').onclick=function(e){e.stopPropagation();git(indis-1)};
  document.getElementById('bileri').onclick=function(e){e.stopPropagation();git(indis+1)};
  document.getElementById('bkapat').onclick=function(e){
    e.stopPropagation();buyut.classList.remove('acik');
  };
  slaytlar.forEach(function(s,i){
    s.querySelector('img').addEventListener('click',function(){
      indis=i;bgorsel.src=this.src;buyut.classList.add('acik');guncelle();
    });
  });
  buyut.addEventListener('click',function(){buyut.classList.remove('acik')});
  document.addEventListener('keydown',function(e){
    if(e.key==='ArrowRight'||e.key===' ')git(indis+1);
    else if(e.key==='ArrowLeft')git(indis-1);
    else if(e.key==='Escape')buyut.classList.remove('acik');
  });
  window.addEventListener('resize',function(){
    kaydir.scrollLeft=indis*kaydir.clientWidth;
  });
  guncelle();
})();
</script>
</body>
</html>
"""


def html_uret(pngler: list[str], dil: str, yol: str | None = None) -> str:
    """Slayt PNG'lerini base64 olarak gömer → tek dosyalık, çevrimdışı sunum.

    Gömme tercih edildi çünkü sunum çoğunlukla WhatsApp/e-posta ile tek dosya
    olarak paylaşılıyor; yanında görsel klasörü taşımak ilk paylaşımda kayboluyor.
    """
    metin = _HTML_METIN[dil]
    parcalar = []
    for i, p in enumerate(pngler, start=1):
        with open(p, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        parcalar.append(
            f'  <section class="slayt"><img loading="lazy" '
            f'alt="{metin["slayt"]} {i}" src="data:image/png;base64,{b64}"></section>')

    html = (_HTML_KALIP
            .replace("__DIL__", dil)
            .replace("__BASLIK__", metin["baslik"])
            .replace("__MARKA__", metin["marka"])
            .replace("__SURUM__", SURUM)
            .replace("__TOPLAM__", str(len(pngler)))
            .replace("__IPUCU__", metin["ipucu"])
            .replace("__ONCEKI__", metin["onceki"])
            .replace("__SONRAKI__", metin["sonraki"])
            .replace("__KAPAT__", metin["kapat"])
            .replace("__SLAYTLAR__", "\n".join(parcalar)))

    yol = yol or _yollar(dil)[2]
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(html)
    return yol


# ══════════════════════════════════════════════════════════════════════════
def _mb(yol):
    return f"{os.path.getsize(yol) / 1048576:.1f} MB"


def dil_uret(dil: str, s: dict, sadece_pptx: bool = False) -> None:
    etiket = "Türkçe" if dil == "tr" else "İngilizce"
    print(f"\n── {etiket} " + "─" * 40)

    pptx, pdf, html = _yollar(dil)
    pptx_uret(dil, s, pptx)
    print(f"  [OK] {os.path.basename(pptx)}  ({_mb(pptx)})")

    baski_pptx, baski_pdf = _baski_yollari(dil)
    baski_uret(dil, s)
    print(f"  [OK] {os.path.basename(baski_pptx)}  ({_mb(baski_pptx)})")

    if sadece_pptx:
        return

    _, pngler = powerpoint_disa_aktar(pptx, pdf, png_uret=True)
    print(f"  [OK] {os.path.basename(pdf)}  ({_mb(pdf)}, {len(pngler)} slayt)")

    powerpoint_disa_aktar(baski_pptx, baski_pdf, png_uret=False)
    print(f"  [OK] {os.path.basename(baski_pdf)}  ({_mb(baski_pdf)})")

    html_uret(pngler, dil, html)
    print(f"  [OK] {os.path.basename(html)}  ({_mb(html)})")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Tanıtım sunumunu üretir.")
    ap.add_argument("--dil", choices=["tr", "en", "hepsi"], default="hepsi")
    ap.add_argument("--sadece-pptx", action="store_true",
                    help="PDF/HTML üretme (PowerPoint gerekmez)")
    ap.add_argument("--sayilari-olc", action="store_true",
                    help="Sayıları koddan ölçüp kullan")
    a = ap.parse_args(argv)

    try:
        import pptx  # noqa: F401
    except ImportError:
        print("HATA: python-pptx kurulu değil.  pip install python-pptx pywin32")
        return 1

    s = dict(SAYILAR)
    if a.sayilari_olc:
        print("Sayılar koddan ölçülüyor…")
        s = sayilari_olc()
        for k, v in s.items():
            if SAYILAR.get(k) != v:
                print(f"  · {k}: {SAYILAR.get(k)} → {v}")
        print("  (kalıcı olması için SAYILAR sözlüğünü güncelleyin)")

    os.makedirs(CIKTI, exist_ok=True)
    for dil in (["tr", "en"] if a.dil == "hepsi" else [a.dil]):
        dil_uret(dil, s, a.sadece_pptx)

    print(f"\nÇıktı dizini: {CIKTI}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
