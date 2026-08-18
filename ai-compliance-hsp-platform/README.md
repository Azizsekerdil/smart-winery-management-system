# AI Compliance Engine + Human Sovereignty Protocol

İki katmanı tek çekirdekte birleştiren uyum ve hak uygulama platformu.

- **Katman A — Compliance:** hangi kural, hangi kanıt, hangi eksik? Sürümlü ve insan
  onaylı kural paketleriyle kanıt tabanlı değerlendirme.
- **Katman B — HSP:** bu makine bu insana ne yapmaya yetkili? Eylemden **önce** verilen,
  gerekçeli ve makbuzlu karar.

> Bu bir hukuki danışmanlık aracı değildir. Platform "uyumludur" demez; kanıtı, eksiği ve
> insan incelemesi gereken noktaları gösterir.

## Durum

| Faz | Kapsam | Durum |
|---|---|---|
| 0 | Keşif, HSP incelemesi, plan, tehdit modeli | **DONE** |
| 1 | Monorepo, DB, auth, kiracı, RBAC, denetim, i18n, Docker | **DONE** |
| 2 | Kural motoru, HRPL, HSP karar motoru, makbuzlar | **DONE** |
| 3-13 | SBOM, privacy, security, AI gateway, simülasyon, UI | Planlı — bkz. [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) |

**46 test geçiyor.** Uygulanmamış hiçbir şey tamamlanmış gösterilmez; eksikler
`NOT_IMPLEMENTED` olarak işaretlidir.

## Çalıştırma

Bağımlılıklar depo kökündeki `.venv` ortamında zaten kuruludur; ek kurulum gerekmez.

```bash
cd ai-compliance-hsp-platform
../.venv/Scripts/python.exe -m uvicorn acp_api.main:app --reload --port 8020 --app-dir apps/api
```

| Adres | İçerik |
|---|---|
| <http://127.0.0.1:8020/saglik> | Sağlık ve yüklü kural paketi sayısı |
| <http://127.0.0.1:8020/docs> | OpenAPI arayüzü |

İlk açılışta veritabanı boş olduğu için rastgele parolalı bir yönetici üretilir ve parola
`data/ILK-GIRIS.txt` dosyasına **bir kez** yazılır. Parola günlüğe veya API yanıtına
yazılmaz; ilk girişten sonra dosyayı silin.

## Testler

```bash
cd ai-compliance-hsp-platform
../.venv/Scripts/python.exe -m pytest -q
```

Kapsam: denetim zinciri bütünlüğü ve kurcalama tespiti, gizli alan düşürme, kiracı
ayrımı, kural motoru (bilinmeyen ve kanıt eksiği), HSP karar sırası, yetenek belirteci
ömrü, uçtan uca API akışı ve iki dilli mesajlar.

## Docker

```bash
docker compose -f deploy/docker-compose.yml up --build
```

## Mimari özet

```
apps/api                HTTP taşıma (FastAPI)
packages/core           yapılandırma, DB, alan modeli, denetim zinciri, i18n
packages/identity       kimlik, yetki kodları, kiracı kapsamı
packages/policy_engine  LegalRulePack şeması, yükleyici, değerlendirme
packages/hsp_core       KNOW/DECIDE/ACT, HRPL, pasaport, karar motoru
rulepacks/              kvkk, gdpr (TASLAK — onaylanmadan değerlendirmeye girmez)
```

Ayrıntı: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
[docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) · [docs/PRIVACY.md](docs/PRIVACY.md) ·
[docs/LICENSE_COMPLIANCE.md](docs/LICENSE_COMPLIANCE.md) ·
[docs/AI_GOVERNANCE.md](docs/AI_GOVERNANCE.md)

## Değişmez davranışlar

Bunlar testle zorlanır, yapılandırmayla kapatılamaz:

- **Fail-closed.** Politika yoksa, süresi dolduysa veya iptal edildiyse karar `DENY`.
- **Bilinmeyen uyumlu değildir.** Eksik bilgi `UNKNOWN` üretir, `COMPLIANT` değil.
- **Taslak kural karar veremez.** Yalnızca insan onaylı `APPROVED` paketler değerlendirilir.
- **Beyan edilmemiş eylem yapılamaz.** Makine pasaportunda olmayan eylem reddedilir.
- **Öğrenme yetkisi eylem yetkisi değildir.** KNOW izni ACT iznini içermez.
- **Reddedilen talep de kayda geçer.** DENY ve REVIEW için de hak makbuzu yazılır.
- **Tek uyum puanı üretilmez.** Sonuç dağılımı raporlanır; gamification yoktur.

## Bilinen eksikler

- Politika ve makine pasaportu süreç belleğinde tutulur; kalıcı depo ve kriptografik imza
  Phase 8 kapsamındadır.
- Kural paketlerindeki kaynaklar `dogrulandi: false` işaretlidir — madde metinleri ve
  tarihler bir uzman tarafından teyit edilmelidir.
- Saklama süreleri, SBOM, PII taraması ve AI gateway henüz yoktur.
