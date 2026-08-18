# Phase 0 — Keşif Raporu

**Kapsam:** `D:\Wine` deposu ve içine yerleştirilen `ai-compliance-hsp-platform`.
**Tarih:** 2026-08-18 · **Durum:** Phase 0 tamamlandı, Phase 1-2 dikey dilimi çalışır durumda.

> Bu rapor makine tarafından üretilen bir envanterdir. Hukuki görüş değildir;
> "uyumludur" sonucu içermez. Doğrulanması gereken noktalar en altta listelidir.

## 1. Depo durumu

| Konu | Bulgu |
|---|---|
| Depo | `Azizsekerdil/smart-winery-management-system` (**private**) |
| Ana dal | `main` |
| Mevcut ürün | Akıllı Şaraphane Yönetim Sistemi — FastAPI + React üretim uygulaması |
| Yeni bileşen | `ai-compliance-hsp-platform/` — ayrı ürün, aynı depo (kullanıcı kararı) |
| Mevcut koda müdahale | **Yok.** `ruff.toml` dosyasına yalnızca yeni dizin için per-file-ignores eklendi. |

Mevcut projenin dosyaları silinmedi, taşınmadı, yeniden yazılmadı. Şaraphane
uygulaması ileride bir **domain adapter** örneği olarak bağlanabilir (Phase 11+).

## 2. Yazılım bileşenleri ve lisans yüzeyi

| Katman | Sayı / teknoloji | Not |
|---|---|---|
| Backend bağımlılıkları | 39 satır (`backend/requirements.txt`) | FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, argon2, PyJWT |
| Frontend bağımlılıkları | 11 runtime + 11 dev | React 19, TypeScript, Vite, Tailwind v4, ECharts |
| Yeni platform | **ek bağımlılık YOK** | Mevcut `.venv` yeniden kullanıldı — bilinçli: tedarik zinciri yüzeyi genişletilmedi |
| Lisans iddiası | `THIRD_PARTY_LICENSES.md` GPL/AGPL/LGPL yok diyor | **REVIEW_REQUIRED** — SBOM ile makine tarafından doğrulanmadı (Phase 3) |

`psycopg` yerine `asyncpg` tercihi lisans gerekçesiyle yapılmış ve belgelenmiş;
bu, license-compliance açısından doğru yönde bir karar örneğidir.

## 3. Kişisel veri yüzeyi (mevcut şaraphane uygulaması)

| Veri | Nerede | Kategori |
|---|---|---|
| Kullanıcı adı, e-posta, ad-soyad | `backend/app/models/user.py` | PERSONAL |
| Parola özeti (Argon2id) | aynı tablo | kimlik doğrulama sırrı |
| IP adresi, denetim izleri | denetim günlüğü | PERSONAL (davranış) |
| Tedarikçi/müşteri irtibat bilgileri | `inventory.py`, `vineyard.py` | PERSONAL |
| Personel eğitim sonuçları | eğitim modülü | PERSONAL (performans) |

**Bulgu:** Şaraphane uygulamasında kişisel veri işleniyor ve denetim günlüğü IP
tutuyor; bu KVKK m.10 aydınlatma ve m.12 güvenlik kurallarını tetikler.
Aydınlatma metni ve saklama süresi kaydı **bulunamadı** → `NON_COMPLIANT`
değil, `UNKNOWN`: aranan kanıt olmayabilir de, başka yerde de olabilir.

## 4. AI ve dış servis yüzeyi

| Sağlayıcı | Konum | Veri çıkışı |
|---|---|---|
| LM Studio | yerel (`localhost:1234`) | makineden çıkmaz |
| Anthropic (Claude) | bulut | **çıkar** — kapsam onayı mevcut |
| NVIDIA Build | bulut | **çıkar** — kapsam onayı mevcut |

Mevcut uygulama harici paylaşımdan önce kapsam onayı gösteriyor. Bu, HSP'nin
`KNOW` alanı için doğru desendir; ancak onayın **kanıtı** (kim, ne zaman, hangi
kayıt kümesi) makbuz olarak saklanmıyor → HSP `RightsReceipt` bunu kapatır.

## 5. Otomasyon ve insan kontrolü

`backend/app/agent/` altındaki AI terminali plan → onay → kontrol noktası →
çalıştır → test → diff → birleştir/geri al zincirini uyguluyor ve dizin dışına
yazmayı kod düzeyinde engelliyor. Bu, HSP `ACT` alanının kısıtlı bir örneğidir;
platform bunu genelleştirir (yetenek belirteci + makbuz + iptal).

## 6. Doğrulanması gereken noktalar

- [ ] Bağımlılık lisansları SBOM ile makinece doğrulanmalı (Phase 3)
- [ ] Aydınlatma metni ve açık rıza kayıtlarının varlığı (Phase 4)
- [ ] Denetim günlüğündeki IP için saklama süresi ve hukuki dayanak
- [ ] Bulut AI sağlayıcılarına aktarımın KVKK m.9 dayanağı ve TIA gerekliliği
- [ ] Kural paketlerindeki madde metinleri ve tarihler — bir uzman kaynakları açıp teyit etmeli
