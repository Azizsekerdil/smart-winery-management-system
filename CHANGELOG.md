# Değişiklik Günlüğü

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) biçimini ve
[Semantik Sürümleme](https://semver.org/lang/tr/) kurallarını izler.

## [Yayımlanmamış]

### Eklendi
- **Uçtan uca test paketi (Playwright)** — gerçek tarayıcıda 42 test: kimlik doğrulama,
  17 ekranın gezinmesi, rol tabanlı erişim, parti izlenebilirliği, yapay zekâ güvenlik
  korkulukları. Ücretli model çağrısı yapmaz.
- **Belge ekran görüntüleri** — `npm run gorseller` ile `docs/screenshots/` altına
  otomatik üretilir; README görsellerle güncellendi
- `tests/test_route_ordering.py` — 150 uç noktanın tamamını tarayıp `{param}` rotası
  tarafından gölgelenen (erişilemez) uçları bulur
- `tests/test_ratelimit.py` — hız sınırı kapsamlandırması (15 test)
- `tests/test_sandbox_kacis.py` — kapatılan sandbox kaçış yolları (23 test)

- **Masaüstü uygulaması (PyWebView + PyInstaller)** — `scripts\masaustu-paketle.ps1`
  ile kurulum gerektirmeyen `dist\Saraphane\Saraphane.exe` üretilir (~75 MB).
  Boş port seçer, sunucuyu kendi içinde başlatır, kendi penceresinde açılır.
- **Derlenmiş arayüzün API ile aynı kökenden sunulması** — `frontend/dist` varsa
  FastAPI onu SPA olarak sunar (istemci rotaları `index.html`'e düşer, yol kaçışı
  engellenir). Yoksa API salt JSON olarak çalışır.

### Düzeltildi
- **PowerShell betikleri Windows'ta çalışmıyordu**: `kurulum.ps1`, `testler.ps1`,
  `yedekle.ps1` ve `masaustu-paketle.ps1` UTF-8 BOM taşımadığı için Windows
  PowerShell 5.1 bunları ANSI olarak okuyor, Türkçe karakterler bozuluyor ve
  **ayrıştırma hatası** veriyordu — yani README'de belgelenen komutlar hiç
  çalışmıyordu. Tüm betikler BOM ile kaydedildi (`tests/test_betikler.py` korur)
- **`GET /maintenance/due` 422 dönüyordu** ve "Yaklaşan bakımlar" listesi hep boş
  kalıyordu: CRUD router'ı `/{item_id}` rotasını `/due`'dan önce kaydediyordu
- **Hız sınırı normal kullanımı engelliyordu**: `/auth/me` her sayfa yüklemesinde
  çağrıldığı hâlde kaba kuvvet için ayrılmış 10/dk sınırına dahildi; sayfayı dakikada
  10 kez yenileyen kullanıcı API'den kilitleniyordu
- Giriş sayfasında belirteç yokken bile `/auth/me` isteği gönderiliyordu

### Güvenlik
- **AI terminali çalışma alanı dışına yazabiliyordu**: `python -c "open('C:/...','w')"`
  izin alıyordu. Satır içi kod çalıştırma (`python -c`, `py -c`, `node -e/-p/--eval/
  --print` ve bitişik yazımları) engellendi
- **Sistem dizini koruması atlatılabiliyordu**: kalıplar yalnızca `\` arıyordu,
  `C:/Windows/...` yazımı geçiyordu. Her iki ayraç da kapsandı
- `npx` yüksek risk sınıfına alındı (uzak paket indirip çalıştırabilir), açık onay ister
- Ayarlar ekran görüntüsünde maskeli anahtarın son karakterleri ve parmak izi de
  yer tutucuyla değiştirilir — depoya hiçbir anahtar türevi girmez

### Sonraki aşama için planlananlar
- Windows kurulum paketi (MSI / Inno Setup) ve kod imzalama
- E2E testlerinin Firefox/WebKit üzerinde de koşturulması
- PostgreSQL üzerinde tam test koşusu
- Sensör/IoT entegrasyonu için WebSocket akışı
- Redis tabanlı hız sınırlama (çok işçili dağıtım)
- `pgvector` ile büyük ölçekli RAG

---

## [0.1.0] — 15.08.2026

İlk sürüm. Bağdan şişeye tüm üretim zinciri, rol tabanlı yetkilendirme, üç yapay zekâ
sağlayıcısı ve güvenli AI terminali.

### Eklendi — Şaraphane çekirdeği

- **48 tablo**luk veri modeli; Alembic ile göç desteği (`0001_ilk_sema`)
- **Bağ ve üzüm kabulü**: bağ, parsel, üzüm çeşidi, tedarikçi; kantar kaydı,
  Brix/pH/asitlik/sıcaklık, kalite sınıfı, QR kodu, fotoğraf ve belge ekleri
- **Parti izlenebilirliği**: `lot_sources` + `lot_links` yönlü çizgesi üzerinde geriye
  ve ileriye izleme, döngü koruması, derinlik sınırı ve kullanıcıya uyarı
- **Tank yönetimi**: doluluk, sıcaklık, temizlik durumu, transferler (kapasite ve
  temizlik denetimli), görsel yerleşim haritası
- **Fermantasyon**: günlük/sensör ölçümleri, eğriler, maya ve katkılar, eşik alarmları,
  6 kurallı anomali tespiti, en küçük kareler ile tahmini bitiş tarihi
- **Laboratuvar**: 15+ parametre, numune yönetimi, spesifikasyon denetimi, onay/red
  iş akışı, görevler ayrılığı (analizi yapan kendi sonucunu onaylayamaz)
- **Reçete ve kupaj**: versiyonlu reçeteler, kupaj senaryoları, hacim ağırlıklı
  alkol/pH/asitlik öngörüsü (pH için H⁺ derişimi), maliyet, yetkili onayı, uygulama
- **Fıçı ve mahzen**: QR kodlu fıçılar, dolum/boşaltım/topping/temizlik geçmişi,
  mahzen haritası, fire takibi, tadım notları
- **Şişeleme**: emir, LOT numarası, hat takibi, ambalaj tüketimi ve bitmiş ürün girişi,
  fire/verim, etiket önizleme, barkod/QR
- **Stok**: FIFO/FEFO tüketim motoru, parti bazlı maliyet, minimum stok alarmı,
  depolar arası transfer, sayım, son kullanma takibi
- **Satın alma ve sevkiyat**: sipariş, mal kabul, müşteri, sevkiyat, teslim
- **Bakım ve temizlik**: ekipman envanteri, periyodik bakım, arıza, CIP doğrulama
- **Maliyet ve raporlama**: parti bazlı maliyet dökümü, kupajda maliyet taşıma,
  fire/verim, Excel/CSV/PDF dışa aktarma
- **Kontrol paneli**: 8 KPI, aktif fermantasyonlar, kritik uyarılar, tank doluluk,
  yaklaşan işlemler, üretim ve stok grafikleri, son faaliyetler, yapay zekâ önerileri

### Eklendi — Güvenlik

- Argon2id parola karması (OWASP parametreleri), parola politikası, otomatik yeniden karma
- JWT erişim + iptal edilebilir yenileme belirteci; hesap kilitleme; kullanıcı
  numaralandırma koruması
- **12 rol / 40+ yetki** ile rol tabanlı yetkilendirme; yetkisiz erişimin denetlenmesi
- API anahtarlarının Fernet ile şifreli saklanması; hiçbir uçtan okunamaması
- Günlük ve denetim kayıtlarında otomatik gizli değer maskeleme (7 anahtar biçimi)
- Hız sınırlama, güvenlik başlıkları, CORS daraltma
- Dosya yükleme doğrulaması (uzantı, boyut, SHA-256)
- **Değiştirilemez denetim günlüğü** (önce/sonra değerleri, IP, AI ve terminal bağlantısı)

### Eklendi — Yapay zekâ

- Ortak **`AIProvider`** soyutlaması; uygulama kodu sağlayıcıdan bağımsız
- **LM Studio** (yerel, anahtarsız), **Claude** (Messages API), **NVIDIA Build**,
  genişletilebilir OpenAI uyumlu sağlayıcı
- Bağlantı testi, model listesi (önbellekli), görev bazlı model yönlendirme, akış,
  yeniden deneme, **güvenli geri dönüş**, token/maliyet kaydı
- **Veri kapsamı önizlemesi**: harici sağlayıcıya veri gitmeden önce onay
- **Sayısal AI çekirdeği** (dil modelinden bağımsız): fermantasyon tahmini, anomali
  tespiti, kalite puanı, risk değerlendirmesi, kupaj öngörüsü, stok ve bakım tahmini
- **RAG**: doküman parçalama, yerel gömme, kosinüs benzerliği, anahtar kelime yedeği
- Yapay Zekâ Çalışma Merkezi: 8 görev türü, konuşma geçmişi, kullanım/maliyet paneli

### Eklendi — AI Terminali

- Plan → onay → Git kontrol noktası → çalıştır → lint+test → diff → birleştir/geri al
- **Yol hapsi**: `AGENT_WORKSPACE` dışına erişim kod düzeyinde engelli
- **Komut politikası**: izin listesi, kabuk zincirleme yasağı, 20+ yıkıcı kalıp kara listesi,
  git/pip/npm alt komut denetimi
- Zaman aşımı, çıktı sınırı, gizli değer maskeleme, alt sürece gizli ortam değişkeni
  aktarılmaması
- Ayrı yetkiler: `ai:terminal` (plan) ve `ai:terminal:approve` (onay + çalıştırma)

### Eklendi — Arayüz

- React 19 + TypeScript (strict) + Vite + Tailwind v4 + ECharts
- 18 sayfa; rol bazlı süzülen menü; koyu/açık tema; şaraphane renk kimliği
- Türkçe arayüz, İngilizce sözlük altyapısı hazır
- İzlenebilirlik çizgesi, fermantasyon eğrisi, tank/mahzen görsel yerleşimi,
  etiket önizleme, maliyet dağılımı

### Eklendi — Araçlar ve dokümantasyon

- `Baslat.bat` tek tık başlatıcı; kurulum, başlatma, test, yedekleme, demo veri betikleri
- LM Studio model değerlendirme betiği ve raporu
- README, ARCHITECTURE, SECURITY, THIRD_PARTY_LICENSES, TEST_REPORT,
  AI_MODEL_EVALUATION, NVIDIA_MODEL_SELECTION
- **225 test**; Ruff + mypy + TypeScript kalite kapıları

### Düzeltildi — Geliştirme sırasında bulunan gerçek hatalar

| Sorun | Çözüm |
|---|---|
| `bottling_orders` ↔ `inventory_items` dairesel yabancı anahtarı tabloların oluşturulmasını engelliyordu | Mantıksal referansa çevrildi |
| NOT NULL sütunlara şemadan `None` gitmesi kayıt oluşturmayı bozuyordu | Şema varsayılanları + CRUD katmanında None süzme |
| `Decimal` değerler denetim günlüğünde JSON'a yazılamıyordu | `to_dict()` içinde `float` dönüşümü |
| `updated_at` alanı asenkron bağlamda `MissingGreenlet` çökmesine yol açıyordu | `to_dict()` yalnızca yüklenmiş alanları okur |
| Pydantic'in tembel ilişkileri okuması kupaj/reçete/sipariş yanıtlarını çökertiyordu | Açık sözlükten doğrulama |
| FIFO çıkışında aynı kod üretilip benzersizlik kısıtı ihlal ediliyordu | Kod üreteci bekleyen nesneleri de dikkate alır |
| CRUD fabrikasında ertelenmiş tip açıklamaları FastAPI şema üretimini bozuyordu | Modülde `from __future__ import annotations` kaldırıldı |
| Akıl yürütme modelleri (Gemma 4) boş yanıt döndürüyordu | `reasoning_tokens` okunur, açıklayıcı hata verilir |
| `system` rolünü desteklemeyen modeller HTTP 400 veriyordu | Sistem yönergesi katlanıp bir kez yeniden denenir |
| Zaman aşımında yeniden deneme bekleme süresini katlıyordu | Zaman aşımında yeniden denenmez |
| `%USERPROFILE%` gibi genişleyen yollar sandbox denetiminden kaçıyordu | Genişleyen yol kalıpları reddedilir |
| Demo verisinde tank hacimleri kapasiteyi aşıyordu | Hacimler kapasiteye uyacak şekilde düzeltildi |
| Demo hasat tarihleri geçmişte kalıp panoyu boş gösteriyordu | Hasat, çalıştırma tarihine göre konumlandırılır |

### Güvenlik notları

- Varsayılan backend portu **8010** (8000 Windows'ta sık kullanılıyor)
- Demo kullanıcılar yalnızca geliştirme içindir; üretim kontrol listesi
  [SECURITY.md](SECURITY.md) içindedir
- LGPL/GPL/AGPL lisanslı hiçbir bağımlılık kullanılmamıştır
