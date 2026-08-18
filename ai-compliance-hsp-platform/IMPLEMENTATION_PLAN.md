# Uygulama Planı — 13 Faz

Durum kodları: **DONE** (kodu + testi var) · **PARTIAL** (çalışır ama eksik) ·
**NOT_IMPLEMENTED** (henüz yok, iddia edilmiyor).

| Faz | Kapsam | Durum |
|---|---|---|
| 0 — Discovery + Patent/Source Safety | Envanter, HSP incelemesi, plan, tehdit modeli, patent taslağı (LOCAL) | **DONE** |
| 1 — Shared Foundation | Monorepo, DB, şema, auth, kiracı, RBAC, denetim/kanıt, i18n, Docker, smoke E2E | **DONE** |
| 2 — Rule/Policy Engines | LegalRulePack, sürüm/onay yönetişimi, HRPL, HSP politika motoru | **DONE** |
| 3 — License/SBOM/Supply Chain | Python/npm tarayıcı, SPDX, notice, CI kapısı | NOT_IMPLEMENTED |
| 4 — Privacy/Data Governance | PII tarayıcı, envanter, akış/soyağacı, ROPA/VERBİS, rıza, saklama, DSR | NOT_IMPLEMENTED |
| 5 — Security | Secret/SAST/zafiyet taraması, yükleme/sandbox, risk motoru | NOT_IMPLEMENTED |
| 6 — AI Gateway/Governance | Sağlayıcı kaydı, maskeleme, yönlendirme, prompt/değerlendirme/maliyet | NOT_IMPLEMENTED |
| 7 — Incident/Vendor/Assessments | DPIA/LIA/TIA/HRIA, tedarikçi/aktarım, ihlal ve süre işleyişi | NOT_IMPLEMENTED |
| 8 — HSP Core (tam) | Kalıcı politika/pasaport deposu, imza, delegasyon, iptal, acil durum override | **PARTIAL** |
| 9 — HSP Simulation | Robot/sensör, bilişsel, dijital ikiz, kamu algoritması demoları | NOT_IMPLEMENTED |
| 10 — Patent R&D Expansion | Doğrulanmış prior-art matrisi, novelty analizi, istem taslakları | **PARTIAL** (yerel) |
| 11 — UX/Reports/Training | Web arayüzü, Privacy & Human Control Center, PDF/XLSX çıktılar | NOT_IMPLEMENTED |
| 12 — CI/CD/Production | Release kapıları, yedek/geri yükleme, izleme, SDK/CLI | NOT_IMPLEMENTED |
| 13 — Hardening/Final | Tehdit/red-team, property testleri, yük, erişilebilirlik | NOT_IMPLEMENTED |

## Phase 8 neden PARTIAL

Çalışan: KNOW/DECIDE/ACT ayrımı, HRPL politika dili, makine pasaportu ve beyan
denetimi, fail-closed karar sırası, tek kullanımlık yetenek belirteci, hash
zincirli hak makbuzu.

Eksik ve **iddia edilmiyor**: politika/pasaport kalıcı depoda değil (süreç
belleğinde), pasaport kriptografik olarak imzalanmıyor, delegasyon zinciri ve
acil durum override akışı yok, belirteç deposu tek süreç içindir.

## Sıradaki üç adım (öncelik sırasıyla)

1. **Phase 8 tamamlama** — politika ve pasaportu veritabanına taşı, pasaport
   imzası ve iptal listesi ekle. HSP'nin geri kalanı bunun üstüne kuruluyor.
2. **Phase 3 (SBOM)** — lisans iddiası şu an belgeye dayanıyor; makine
   doğrulaması olmadan `THIRD_PARTY_LICENSES.md` bir taahhüt değil, bir niyet.
3. **Phase 4 (privacy)** — şaraphanedeki kişisel veri yüzeyi için ROPA ve
   saklama süresi; KVKK m.10/m.12 kuralları bugün `UNKNOWN` üretiyor.
