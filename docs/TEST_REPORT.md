# Test Raporu

**Tarih:** 15.08.2026
**Ortam:** Windows 11 Pro (10.0.26200) · Python 3.14.0 · Node.js 24.15.0
**Donanım:** AMD Ryzen 9 7845HX (12 çekirdek / 24 iş parçacığı) · 31 GB RAM · NVIDIA RTX 4060 Laptop

---

## Özet

| Kalite kapısı | Kapsam | Sonuç |
|---|---|---|
| **Ruff** (kod kalitesi + bandit güvenlik) | `backend/`, `tests/`, `scripts/` | ✅ **All checks passed** |
| **mypy** (statik tip denetimi) | 84 kaynak dosya | ✅ **Success: no issues found** |
| **pytest** (backend) | 494 test | ✅ **494 geçti / 0 başarısız** |
| **Playwright** (uçtan uca, gerçek tarayıcı) | 42 test | ✅ **42 geçti / 0 başarısız** (1,0 dk) |
| **TypeScript** (frontend + E2E) | `tsc -b`, `strict` kip | ✅ **Hata yok** |
| **Vite production build** | Frontend paketleme | ✅ **Başarılı** |
| **PyInstaller masaüstü paketi** | `Saraphane.exe` (76 MB) | ✅ **Üretildi ve çalıştırıldı** |
| **MSI kurulum paketi** | `Saraphane-0.1.0-x64.msi` (36,6 MB) | ✅ **Üretildi ve içeriği doğrulandı** |
| **Kod imzalama hattı** | signtool + RFC 3161 | ✅ **Geçici sertifikayla uçtan uca sınandı** |
| **Alembic migration** | 50 tablo | ✅ **Üretildi ve uygulandı** (`0001_ilk_sema` → `560ad4aebe38`) |

Yeniden çalıştırmak için: `.\Testleri-Calistir.bat`

---

## Kod ölçüsü

| Bileşen | Dosya | Satır |
|---|---|---|
| Backend (`backend/app`) | 75 | 20.693 |
| Testler (`tests`) | 9 | 2.915 |
| Frontend (`frontend/src`) | 30 | 8.955 |
| Alembic göçleri | 2 | 1.867 |
| PowerShell betikleri | 5 | 482 |
| AI değerlendirme betiği | 1 | 354 |
| **Toplam** | **122** | **35.266** |

**API yüzeyi:** 150 uç nokta / 224 işlem · **Veri modeli:** 48 tablo

---

## Test dağılımı

### Backend (pytest)

| Dosya | Test | Kapsam |
|---|---|---|
| `test_sandbox.py` | 66 | AI terminali güvenlik sınırları |
| `test_ai_providers.py` | 35 | Sağlayıcı soyutlaması, hata toleransı |
| `test_reports_exports.py` | 29 | Maliyet, raporlar, dışa aktarma |
| `test_winery_flow.py` | 25 | Uçtan uca şaraphane iş akışı |
| `test_sandbox_kacis.py` | 23 | Kapatılan sandbox kaçış yolları |
| `test_security_masking.py` | 23 | Gizli bilgi maskeleme ve şifreleme |
| `test_permissions.py` | 17 | Rol tabanlı yetkilendirme |
| `test_auth.py` | 16 | Kimlik doğrulama ve oturum |
| `test_ratelimit.py` | 15 | Hız sınırı kapsamlandırması |
| `test_inventory.py` | 14 | Stok, FIFO/FEFO, satın alma, sevkiyat |
| `test_istatistik.py` | 34 | İstatistik uçları ve yetki ayrımı |
| `test_yedekleme.py` | 32 | Yedekleme, yol kaçışı, yetki |
| `test_dil.py` | 20 | Accept-Language ve iki dilli etiketler |
| `test_egitim.py` | 15 | Eğitim ilerlemesi ve izolasyon |
| `test_egitim_icerik.py` | 12 | Eğitim içeriğinin bütünlüğü |
| `test_ceviri_butunlugu.py` | 7 | Sözlük anahtar kümesi eşitliği |
| `test_msi_paketi.py` | 20 | MSI/imzalama yapılandırması |
| `test_ilk_kurulum.py` | 10 | İlk açılışta yönetici hesabı |
| `test_betikler.py` | 19 | PowerShell betik kodlaması (BOM / mojibake) |
| `test_veri_koku.py` | 15 | Veri kökünün kaynak kökünden ayrılması |
| `test_spa_sunumu.py` | 12 | Arayüzün API ile aynı kökenden sunulması |
| `test_gizli_kaliciligi.py` | 8 | Şifreleme anahtarının kalıcılığı |
| `test_sema_yukseltme.py` | 8 | Sürüm yükseltmesinde şema ve veri |
| `test_ai_reasoning.py` | 5 | Akıl yürütme modeli token bütçesi |
| `test_route_ordering.py` | 2 | Rota gölgelenmesi (150 uç tarama) |
| **Toplam** | **494** | |

### Uçtan uca (Playwright · Chromium 1440×900 · tr-TR)

| Dosya | Test | Kapsam |
|---|---|---|
| `01-kimlik.spec.ts` | 6 | Giriş, hatalı parola, çıkış, oturum kalıcılığı |
| `02-gezinme.spec.ts` | 5 | 17 ekranın açılması, tema, dil, 404 |
| `03-yetki.spec.ts` | 7 | Rol tabanlı erişim (menü **ve** doğrudan adres) |
| `04-izlenebilirlik.spec.ts` | 5 | Parti zinciri, çizge, işlem geçmişi |
| `05-yapay-zeka.spec.ts` | 19 | Harici paylaşım onayı, komut politikası, maskeleme |
| **Toplam** | **42** | |

E2E testleri ücretli model çağrısı yapmaz; yapay zekâ tarafında yalnızca yerel sayısal
analizler, veri kapsamı önizlemesi ve komut denetimi sınanır.

---

## 1. Kimlik doğrulama ve oturum (16 test)

✅ Sağlık kontrolü · başarılı giriş · hatalı parola · olmayan kullanıcıda **aynı yanıt**
(kullanıcı numaralandırma engellendi) · 5 denemeden sonra **hesap kilitleme (423)** ·
belirteçsiz/geçersiz belirteçle erişim reddi · `me` uç noktasının yetki listesi
döndürmesi · belirteç yenileme · çıkışta yenileme belirtecinin **iptal edilmesi** ·
parola değiştirme · 4 farklı **zayıf parolanın reddi** · parola karmasının yanıtlarda
görünmemesi.

## 2. Yetkilendirme (18 test)

✅ Denetçi rolünde **hiçbir yazma yetkisi olmaması** · sistem yöneticisinde tüm
yetkilerin bulunması · laboratuvar teknisyeninin **kendi sonucunu onaylayamaması** ·
AI terminal onay yetkisinin yalnızca sistem yöneticisinde olması · rol birleştirme ·
bilinmeyen rolün yok sayılması · rol bazlı API erişimi (bağcı 201 / enolog 403 /
denetçi 403) · **yetkisiz erişimin denetim günlüğüne yazılması** · son aktif sistem
yöneticisinin pasife alınamaması · AI terminaline yetkisiz erişimin reddi.

## 3. Şaraphane iş akışı (25 test)

✅ **Üzüm kabulü** — kayıt, tutar hesabı, brüt−dara=net tutarsızlığının reddi, QR üretimi
(gerçek PNG doğrulandı)
✅ **Parti** — çoklu üzüm kabulünden parti oluşturma, **geriye izlemede iki kaynağın da
görünmesi**, zaman çizelgesi
✅ **Bölme** — hacim düşümü, izlenebilirlik bağlantısının korunması, aşırı bölmenin reddi
✅ **Tank transferi** — hacim güncellemeleri, tank durumlarının değişmesi, **kapasite
aşımının reddi**, aynı tanka transferin reddi
✅ **Fermantasyon** — başlatma, aynı partide ikinci fermantasyonun reddi, ölçüm girişi,
eğri üretimi ve **tahmini bitiş**, sıcaklık aşımında **anomali + uyarı**, hedef Brix'e
ulaşınca **otomatik tamamlanma ve parti aşamasının ilerlemesi**, boş ölçümün reddi,
katkı maddesi
✅ **Laboratuvar** — numune → sonuç → onay akışı, **teknisyenin onaylayamaması**,
enologun onaylaması, onaylanmış sonucun değiştirilememesi, spesifikasyon dışı sonuçta
**otomatik uyarı**, SO₂ tutarsızlığının reddi
✅ **Kupaj** — senaryo oluşturma, oran hesabı, **onaysız uygulamanın reddi**, onay,
uygulama, **iki kaynak partinin de izlenebilirlikte görünmesi**, kaynak hacim düşümü
✅ **Şişeleme** — emir, LOT numarası, başlatmadan bitirmenin reddi, hat başlatma,
tamamlama, **ambalaj stoğunun otomatik düşmesi**, **bitmiş ürünün stoğa girmesi**,
ileriye izlemede şişeleme emrinin görünmesi, etiket önizleme, hacim aşımının reddi
✅ **Fıçı** — dolum, aşırı dolumun reddi, boşaltım, mahzen haritası
✅ **Kontrol paneli** — KPI'lar, aktif fermantasyonlar, tank doluluk

## 4. Stok (14 test)

✅ Stok girişi ve seviye hesabı
✅ **FIFO** — eski partiden önce tüketim, kalan miktarın doğrulanması (1000 adet ESKİ
8,00 TRY + 200 adet YENİ 12,00 TRY)
✅ **FEFO** — son kullanma tarihi yakın partinin önce tüketilmesi (giriş sırasına
bakılmaksızın)
✅ Yetersiz stokta çıkışın reddi · minimum stok altında **otomatik uyarı** · depolar arası
transfer · aynı depoya transferin reddi · sayım düzeltmesi · son kullanma tarihi
yaklaşanlar
✅ **Satın alma** — sipariş, KDV hesabı, mal kabul → stok girişi, fazla teslimin reddi
✅ **Sevkiyat** — oluşturma, sevk → stok çıkışı, teslim, sevk edilmiş kaydın
değiştirilememesi, stoksuz sevkiyatın reddi

## 5. AI terminali güvenliği (66 test)

Bu, ürünün en kritik güvenlik kontrolüdür ve en yoğun test edilen alandır.

✅ **Yol hapsi** — `C:\Windows\System32`, `C:\Users\Public`, `..\..\`, `D:\BaskaProje`,
UNC yolu, `%USERPROFILE%\.ssh\id_rsa`, `/etc/passwd` **reddedildi**; çalışma alanı içi
yollar kabul edildi; `..` normalize edildikten sonra denetlendi
✅ **Yasaklı komutlar (19 örnek)** — `rm -rf`, `del /s /q`, `Remove-Item -Recurse`,
`format C:`, `reg add`, `netsh firewall`, `Set-MpPreference`, `shutdown`, `taskkill`,
`curl`, `Invoke-WebRequest`, `git push`, `npm publish`, `alembic downgrade`,
`type .env`, `cat ~/.ssh/id_rsa`, `net user`, `icacls` — hepsi engellendi
✅ **Kabuk zincirleme (6 örnek)** — `&&`, `;`, `|`, `>`, `$( )`, `&` engellendi
(izin listesini atlatma yolu kapalı)
✅ İzin listesi dışı çalıştırılabilir (`powershell`) engellendi · çok satırlı komut
engellendi · git yıkıcı alt komutları (`clean`, `remote`, `gc`) engellendi
✅ Geliştirme komutları (9 örnek) izinli · yüksek riskli komutlar **işaretlendi**
✅ **Plan riski** — yıkıcı plan "engellendi", çalışma alanı dışı dosya "engellendi",
hassas dosya (sandbox.py, permissions.py) "yüksek risk"
✅ **API akışı** — engellenen planın **onaylanamaması (409)**, onaysız çalıştırmanın
reddi (409), çalışma alanı dışı `cwd` reddi (403), engellenen komut denemesinin
**denetim günlüğüne yazılması**
✅ **Uçtan uca kanıt:** sandbox dışına dosya yazma denemesi hem reddedildi hem de
hedef dosyanın **fiilen oluşmadığı** doğrulandı

## 6. Gizli bilgi maskeleme (23 test)

✅ 7 farklı anahtar biçimi (Anthropic, NVIDIA, OpenAI, GitHub, JWT, AWS, kendi
belirtecimiz) log metninden temizlendi
✅ `anahtar=değer` kalıpları maskelendi · iç içe sözlük ve listelerde maskeleme ·
zararsız metnin **değişmemesi** · standart logging filtresi
✅ Şifreleme gidiş-dönüş · bozuk şifreli değerin güvenli davranışı · aynı değerin
**farklı şifreli metin** üretmesi (rastgele IV) · maskelemenin yalnızca son 4 karakteri
göstermesi · parmak izinin geri döndürülemezliği
✅ **API anahtarının hiçbir uç noktadan okunamaması** · anahtar değişikliğinin denetime
**maskeli** yazılması · parolanın denetim günlüğünde görünmemesi (`$argon2` dahil) ·
anahtar silme · **denetim kaydının silinememesi (405)** · güvenlik başlıkları

## 7. Yapay zekâ sağlayıcıları (27 test)

✅ Tüm sağlayıcıların ortak arabirimi uygulaması · sınır işaretlerinin doğruluğu
(`requires_api_key`, `is_external`) · **hassas görevlerin öncelikle yerel modele
yönlendirilmesi** · token tahmini · maliyet hesabı
✅ OpenAI uyumlu sohbet ve model listesi (sahte HTTP taşıyıcısı) · 5 HTTP hata kodunun
doğru sınıflandırılması · **hata mesajında anahtarın sızmaması** · bağlantı hatasında
anlaşılır Türkçe mesaj
✅ Claude istek biçimi (`system` ayrı alan, `x-api-key`, `anthropic-version`) ·
anahtarsız çalışmada yönlendirici hata · model listesi
✅ NVIDIA OpenAI uyumluluğu · anahtarsız durumda `build.nvidia.com` yönlendirmesi ·
varsayılan adres
✅ LM Studio anahtar gerektirmemesi · **kapalıyken uygulamanın çökmemesi** ve
"LM Studio uygulamasını açıp yerel sunucuyu başlatın" mesajı
✅ **Tüm sağlayıcılar kapalıyken** sohbetin 503 + Türkçe açıklama döndürmesi
✅ Veri kapsamı önizlemesi — harici sağlayıcıda **uyarı**, yerel sağlayıcıda "veriler
makineden çıkmaz"
✅ Sayısal özelliklerin (kalite puanı, stok/bakım tahmini) **sağlayıcısız çalışması**

## 8. Raporlar ve dışa aktarma (26 test)

✅ Excel (zip yapısı), CSV (UTF-8 BOM + Türkçe karakterler + `;` ayracı), PDF
(`%PDF-` başlığı ve `%%EOF`) üretimi
✅ Parti maliyeti — üzüm/işçilik/enerji bileşenleri, litre başı maliyet, oranların
ayarlanabilirliği
✅ **Kupaj maliyetinin kaynak partilerden oransal taşınması**
✅ Üretim özeti · 5 rapor × 3 biçim = **15 dışa aktarma kombinasyonu**
✅ İzlenebilirlik raporu (lot_id zorunluluğu dahil) · bilinmeyen rapor reddi ·
**dışa aktarmanın denetim günlüğüne yazılması** · yetkisiz kullanıcının reddi

---

## Canlı entegrasyon doğrulaması (LM Studio)

Gerçek yerel model (`qwen/qwen3-vl-8b`) ile uçtan uca çalıştırıldı:

| Adım | Sonuç |
|---|---|
| Giriş | ✅ `enolog` / Dr. Mehmet Aksoy |
| Sağlayıcı bağlantı testi (sohbetli) | ✅ 478 ms · yanıt: `BAĞLANTI TAMAM` |
| Model listesi | ✅ 6 model |
| Veri kapsamı önizlemesi | ✅ `harici=False` · 2 kayıt · 1.063 karakter |
| **Parti verisiyle gerçek sohbet** | ✅ 774+703 token · 51,8 sn · tutarlı Türkçe enolojik yanıt |
| Fermantasyon tahmini (LLM'siz) | ✅ Tahmini bitiş + hız gerekçesi |
| Risk + LLM yorumu | ✅ `severity=uyari` · Türkçe değerlendirme |
| Kullanım kaydı | ✅ 6 istek · 1.372+1.041 token |
| Denetim günlüğü | ✅ 4 AI istek kaydı · **veri kapsamı kayıtlı** |

Model karşılaştırması: [`AI_MODEL_EVALUATION.md`](AI_MODEL_EVALUATION.md)

---

## Testlerin ortaya çıkardığı ve düzeltilen gerçek hatalar

Bu testler yalnızca doğrulama yapmadı; **10 gerçek hata buldu** ve hepsi düzeltildi:

| # | Hata | Kök neden | Düzeltme |
|---|---|---|---|
| 1 | Tablolar oluşturulamıyor/silinemiyor | `bottling_orders` ↔ `inventory_items` **dairesel FK** | `inventory_items.bottling_order_id` mantıksal referansa çevrildi |
| 2 | Kayıt oluşturma 409 veriyor | Şema NOT NULL sütunlara `None` gönderiyordu | Şemalara varsayılan doldurma + CRUD katmanında None süzme |
| 3 | Denetim günlüğü 500 veriyor | `Numeric` sütunlar `Decimal` döndürüyor, JSON'a yazılamıyor | `to_dict()` içinde `Decimal → float` |
| 4 | `MissingGreenlet` çökmesi | `updated_at` UPDATE sonrası "expired"; asenkron bağlamda senkron SELECT | `to_dict()` yalnızca **yüklenmiş** alanları okur |
| 5 | Kupaj/reçete/sipariş yanıtları çöküyor | Pydantic, ORM'den **tembel ilişkiyi** okumaya çalışıyor | Açık sözlükten doğrulama |
| 6 | FIFO çıkışında benzersizlik ihlali | Kod üreteci **bekleyen** nesneleri görmüyordu | `session.new` de dikkate alınır |
| 7 | FastAPI şema üretimi patlıyor | CRUD fabrikasında ertelenmiş açıklamalar yerel adları çözemiyor | Modülde `from __future__ import annotations` kaldırıldı |
| 8 | Gemma 4 **boş yanıt** veriyor | Akıl yürütme modeli bütçeyi düşünmeye harcıyor | `reasoning_tokens` okunur, açık hata verilir |
| 9 | BioMistral **HTTP 400** veriyor | Sohbet şablonu `system` rolünü desteklemiyor | Sistem yönergesi katlanıp bir kez yeniden denenir |
| 10 | Zaman aşımı süresi katlanıyor | Yeniden deneme yavaş modelde 2× bekleme | Zaman aşımında **yeniden denenmez** |

Ayrıca `%USERPROFILE%` gibi ortam değişkeni içeren yolların sandbox kontrolünde
gözden kaçtığı fark edildi ve **derinlemesine savunma** olarak reddedilmesi eklendi.

### Uçtan uca testlerin ortaya çıkardığı hatalar

Playwright paketi eklendiğinde **5 hata daha** bulundu ve düzeltildi. Üçü güvenlik
etkili olduğu için ayrıca gerileme testi yazıldı.

| # | Hata | Kök neden | Düzeltme | Gerileme testi |
|---|---|---|---|---|
| 11 | `GET /maintenance/due` **422** dönüyor, "Yaklaşan bakımlar" listesi hep boş | CRUD router'ı `/{item_id}` rotasını `/due`'dan **önce** kaydediyor; `"due"` tamsayıya çevrilmeye çalışılıyor | `ops.py` içinde `maint_extra` router'ı CRUD'dan önce kaydedildi | `test_route_ordering.py` — 150 ucun tamamını tarar |
| 12 | Sayfayı dakikada 10 kez yenileyen kullanıcı **API'den kilitleniyor** | `/auth/me` her sayfa yüklemesinde çağrılıyor ama kaba kuvvet için ayrılmış katı `/auth` sınırına dahil | Katı sınır yalnızca `login` / `refresh` / `change-password` uçlarına uygulanır; sayaç modül bazında ayrıştırıldı | `test_ratelimit.py` (15 test) |
| 13 | **AI terminali çalışma alanı dışına yazabiliyordu** — `python -c "open('C:/...','w')"` izin alıyordu | Satır içi kod, yol denetiminden geçmez: argüman bir "yol" gibi görünmez ama çalıştığında istediği dosyayı açar | `python -c`, `py -c`, `node -e/-p/--eval/--print` ve bitişik yazımları engellendi | `test_sandbox_kacis.py` |
| 14 | Sistem dizini koruması `C:/Windows/...` yazımıyla **atlatılabiliyordu** | Kara liste yalnızca ters bölü (`\`) arıyordu; Windows her iki ayracı da kabul eder | Kalıp her iki ayracı da kapsayacak şekilde genelleştirildi | `test_sandbox_kacis.py` |
| 15 | Giriş sayfasında gereksiz **401** isteği | Belirteç yokken de `/auth/me` çağrılıyordu | `beniYukle()` belirteç yoksa isteği atlar | `01-kimlik.spec.ts` konsol denetimi |

Ek olarak `npx`, yerelde kurulu olmayan bir paketi indirip çalıştırabildiği için
**yüksek risk** sınıfına alındı ve açık onay ister hâle getirildi.

### Masaüstü paketleme sırasında bulunan hatalar

| # | Hata | Kök neden | Düzeltme | Gerileme testi |
|---|---|---|---|---|
| 16 | **`kurulum.ps1`, `testler.ps1`, `yedekle.ps1` hiç çalışmıyordu** — ayrıştırma hatası veriyorlardı | Dosyalar UTF-8 BOM taşımıyordu; Windows PowerShell 5.1 onları sistem ANSI kod sayfasıyla okuyor, Türkçe karakterler bozulunca sözdizimi kırılıyordu. README'de belgelenen komutların tamamı etkileniyordu | Tüm `.ps1` dosyaları UTF-8 BOM ile kaydedildi | `test_betikler.py` (19 test) |
| 17 | Paketlenmiş uygulamada **veritabanı her kapanışta kaybolurdu** | `PROJECT_ROOT` `__file__`'dan türetiliyor; PyInstaller içinde bu geçici açılım dizinini (`sys._MEIPASS`) gösterir | Donmuş çalıştırmada kök, çalıştırılabilir dosyanın yanındaki dizin kabul edilir | Paket duman testi (veri kalıcılığı doğrulandı) |
| 18 | E2E dosyaları **hiçbir tip denetiminden geçmiyordu** | `tsconfig.app.json` yalnızca `src` klasörünü kapsıyor, kalite kapısı da yalnızca onu çalıştırıyordu | `tsconfig.e2e.json` eklendi; kalite kapısı `tsc -b` kullanıyor | Kalite kapısının kendisi |

Masaüstü paketi çalıştırılarak doğrulandı: rastgele boş port seçimi, sunucunun
kendi içinde başlaması, arayüzün `text/html` olarak sunulması, `data\` ve `logs\`
klasörlerinin çalıştırılabilir dosyanın yanında oluşması.

### MSI ve kod imzalama sırasında bulunan hatalar

Dört paralel analiz ajanı planı bağımsız olarak inceledi ve **beşi kritik olmak
üzere altı hata** buldu. Hepsi düzeltildi ve gerileme testi yazıldı.

| # | Hata | Etki | Gerileme testi |
|---|---|---|---|
| 19 | **Kurulu sürümde API anahtarları kalıcı olarak kayboluyordu** — `.env` Program Files altında yazılamadığı için `SECRETS_ENCRYPTION_KEY` her açılışta yeniden üretiliyordu. `decrypt_secret` çözemediğinde **hata vermeden boş dize** döndüğü için kullanıcı "anahtar yok" sanıyordu. Aynı sebeple her açılışta tüm oturumlar düşüyordu | Sessiz veri kaybı | `test_gizli_kaliciligi.py` (8) |
| 20 | **Program Files'a kurulan uygulama hiç açılmıyordu** — `get_settings()` modül içe aktarımında `mkdir` çağırıyor, `PermissionError` atıyordu. `console=False` olduğu için kullanıcı 60 saniye bekleyip **hiçbir şey** görmüyordu | Uygulama açılmıyor | `test_veri_koku.py` (15) |
| 21 | **Sürüm yükseltmesi uygulamayı bozuyordu** — `create_all` mevcut tabloya sütun eklemez; 0.1.0 → 0.2.0 geçişinde uygulama açılıp ilk ekranda `no such column` veriyordu. Alembic paketleniyor ama `alembic.ini` pakete girmiyor ve hiç çalıştırılmıyordu | Yükseltme sonrası kullanılamaz | `test_sema_yukseltme.py` (8) |
| 22 | **Geliştirici veritabanı pakete sızıyordu** — `dist\Saraphane\data\winery.db` (+ 3,5 MB WAL) ve `logs\app.log`. MSI bileşeni olsaydı Denetim Masası'ndaki "Onar" müşterinin canlı verisini ezerdi | Veri sızıntısı + veri kaybı | `test_msi_paketi.py` (20) |
| 23 | **`os.access(yol, os.W_OK)` Windows'ta yanıltıcı** — `C:\Program Files` için `True` dönüyor ama yazma `PermissionError` veriyor (ölçüldü). CPython yalnızca salt-okunur özniteliğe bakar, ACL'leri değerlendirmez | Yanlış dizin seçimi | `test_veri_koku.py` |
| 24 | **Üretici imzalarını silme riski** — paketteki 203 ikiliden 141'i Microsoft, 26'sı Python Software Foundation imzalı. Toptan yeniden imzalamak bu imzaları siler | Güven zinciri zayıflaması | `test_msi_paketi.py` |

**Lisans bulgusu:** WiX Toolset v7, OSMF EULA'sının kabulünü zorunlu tutuyor;
bu sözleşme yıllık brüt geliri 10.000 USD üzerindeki ticari kullanıcılara aylık
ücret yükümlülüğü getiriyor. Projenin "yalnızca ticari kullanıma uygun izinli
lisans" kuralı gereği **v5.0.2 (MS-RL, ücretsiz)** seçildi.

### Gerçek kurulum testi (kullanıcı onayıyla)

MSI `C:\Program Files\Saraphane` altına **fiilen kuruldu** ve çalıştırıldı.

| Doğrulanan | Sonuç |
|---|---|
| `msiexec /i ... /qn` | Çıkış kodu **0** |
| Program Files içeriği | 307 dosya, 76,4 MB |
| Programlar ve Özellikler kaydı | Ad, sürüm, yayıncı doğru |
| Başlat menüsü + masaüstü kısayolu | Oluşturuldu; hedef ve simge doğru |
| `data\` / `logs\` Program Files'a sızdı mı | **Hayır** |
| Uygulama normal kullanıcı olarak açıldı mı | **Evet** — 127.0.0.1:49238 |
| Veri nereye yazıldı | **`%LOCALAPPDATA%\Saraphane`** (kurulum dizinine değil) |
| Şema | Alembic `0001`, 49 tablo |
| Arayüz | HTTP 200, `text/html` |

**Kurulum testi bir kusur daha ortaya çıkardı (#25):** şema doğru kuruluyordu
ama **kullanıcı tablosu boştu** — demo verisi yalnızca `scripts\demo-veri.ps1`
ile elle yükleniyor ve gerçek bir şaraphaneye kurgusal veri yüklemek doğru
değil. Sonuç: uygulama açılıyor, giriş ekranı geliyor, **hiçbir parola
çalışmıyordu**. Ürün kutudan çıkınca kullanılamaz durumdaydı.

Çözüm (`app/db/ilk_kurulum.py`): kullanıcı tablosu boşsa rastgele parolalı bir
yönetici hesabı oluşturulur, parola veri klasöründeki `ILK-GIRIS.txt` dosyasına
bir kez yazılır ve ilk girişte değiştirilmesi zorunlu tutulur. Parola günlüğe
yazılmaz. Uçtan uca doğrulandı: dosyadaki parolayla API üzerinden giriş yapıldı
(41 yetki), yanlış parola 401 döndü, ikinci açılışta yeni hesap oluşmadı.
Gerileme testi: `test_ilk_kurulum.py` (10 test).

> **Tamamlanmayan adım:** Yükseltme (0.1.0 → 0.1.1) ve kaldırma döngüsü
> çalıştırılamadı; her ikisi de yönetici yükseltmesi gerektiriyor ve UAC onayı
> alınamadı. Kurulum ve çalıştırma doğrulandı, yükseltme/kaldırma doğrulanmadı.

**İmzalama hattı doğrulaması:** Geçici, kendinden imzalı bir sertifikayla uçtan
uca sınandı. Doğrulanan davranışlar: imzasız `Saraphane.exe` SHA-256 + RFC 3161
zaman damgasıyla imzalandı, MSI içeriğinden **sonra** imzalandı,
`python314.dll`'in Python Software Foundation imzası **korundu**. Test sertifikası
yalnızca `CurrentUser\My` deposunda oluşturuldu, Güvenilir Kök deposuna
dokunulmadı ve test sonunda silindi.

> Zaman damgasının neden vazgeçilmez olduğunun canlı kanıtı paketin içinde:
> `python314.dll`'in imzalayan sertifikası 10 ay, ara CA'sı 4 ay önce süresi
> dolmuş olmasına rağmen imza hâlâ geçerli — çünkü sertifika geçerliyken zaman
> damgası alınmış.

**Altyapı sorunu:** Playwright izleme dosyalarını Vite'ın izlediği klasöre yazıyordu;
her dosya bir HMR yeniden yüklemesi tetikliyor ve geliştirme sunucusunu çökertiyordu.
Çıktı dizini `frontend/.playwright/` altına taşındı ve Vite izleme dışına alındı.
Ayrıca testler rol başına bir kez giriş yapıp oturumu yeniden kullanacak şekilde
düzenlendi; koşu süresi **3,7 dk → 1,0 dk**'ya indi.

---

## Bilinen sınırlar

| Konu | Durum |
|---|---|
| Frontend uçtan uca (E2E) testleri | ✅ Var — Playwright ile 42 test, Chromium üzerinde |
| Tarayıcı çeşitliliği | Yalnızca Chromium. Firefox/WebKit projeleri `playwright.config.ts`'e eklenebilir |
| Claude **canlı** testi | Yapılmadı — API anahtarı tanımlı değil. Sahte taşıyıcıyla protokol uyumu tam olarak test edildi |
| NVIDIA **canlı** testi | ✅ Yapıldı — `nemotron-3-ultra-550b-a55b`, küçük istek |
| Yük ve başarım testi | Yapılmadı |
| PostgreSQL üzerinde test | Yapılmadı — testler SQLite üzerinde çalışır; `asyncpg` sürücüsü kurulu ve `DATABASE_URL` ile devreye girer |
| Kapsam (coverage) yüzdesi | Ölçülmedi; `-Kapsam` anahtarıyla üretilebilir |
