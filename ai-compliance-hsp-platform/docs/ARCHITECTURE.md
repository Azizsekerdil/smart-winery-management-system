# Mimari

## Katmanlar

```
apps/api                HTTP taşıma (FastAPI). İş kuralı YOK.
packages/core           yapılandırma, DB, alan modeli, denetim zinciri, i18n, hashing
packages/identity       kimlik, parola/belirteç, yetki kodları, kiracı kapsamı
packages/policy_engine  LegalRulePack şeması, yükleyici, değerlendirme motoru
packages/hsp_core       taksonomi (KNOW/DECIDE/ACT), HRPL, makine pasaportu, karar motoru
rulepacks/              sürümlü hukuki kural paketleri (JSON)
tests/                  46 test — birim, motor ve uçtan uca
```

Bağımlılık yönü tek yönlüdür: `apps/api → packages/*`. Hiçbir paket `apps/api` modülünü
import etmez; bu yüzden motorlar HTTP olmadan da test edilir (HSP ve kural motoru
testleri sunucu ayağa kaldırmaz).

## Neden iki katman tek çekirdek

Katman A (uyum) ve Katman B (HSP) aynı kimlik, aynı kiracı modeli, aynı denetim zinciri
ve aynı sürüm/onay yönetişimini kullanır. Ayrı ürünler olsaydı iki ayrı denetim günlüğü,
iki ayrı yetki modeli ve iki ayrı kanıt formatı doğardı — ve "bu karar hangi kurala
dayanıyordu" sorusu iki sistemi karşılaştırmayı gerektirirdi.

## Karar akışı (HSP)

```
Eylem isteği ─► pasaportta beyan var mı?       yoksa  ─► DENY
             ─► politikada açık DENY var mı?   varsa  ─► DENY
             ─► eylem geri alınamaz mı?        insan onayı yoksa ─► REVIEW
             ─► koşulları sağlayan ALLOW?      varsa  ─► ALLOW + yetenek belirteci
             ─► hiçbiri                               ─► politika varsayılanı (DENY)
```

Her sonuç — DENY ve REVIEW dahil — bir **hak makbuzu** üretir. Reddedilen talebin izi
kalmasaydı, kişi kendisi hakkında ne istendiğini hiç öğrenemezdi.

## Kanıt bütünlüğü

Denetim olayları ve hak makbuzları kiracı başına hash zinciriyle bağlanır
(`onceki_ozet` + kanonik JSON → SHA-256). Uygulama katmanında güncelleme veya silme yolu
yoktur; veritabanına doğrudan erişen biri kaydı değiştirirse zincir doğrulaması bozulur ve
`/api/v1/denetim/dogrula` ilk bozuk kaydı gösterir.

Bu **kurcalamaya dirençli**dir (tamper-evident), kurcalamaya **karşı korumalı** değildir.
Ayrım bilinçli olarak korunur: ikincisi donanım güven kökü ve harici zaman damgası
gerektirir (Phase 12+).

### Zaman biçimi tuzağı

Zincire giren zaman `zaman_metni()` ile UTC olarak normalleştirilir. SQLite saat dilimini
saklamaz; kayıt yazılırken tz-aware olan değer geri okunduğunda naive döner ve
`isoformat()` farklı bir metin üretir. Bu fark özeti bozar — yeni yazılmış bir zincir
doğrulamada geçersiz çıkar. Hata geliştirme sırasında testle yakalandı.

## Kiracı izolasyonu

Kiracı kapsamlı her tabloda `kiraci_id` vardır ve sorgular `acp_identity.kapsam`
yardımcılarından geçer. Bulunamayan kayıt ile başka kiracının kaydı aynı sonucu (`None`)
döndürür — farklı davranmak, kayıt kimliklerinin varlığını sızdıran bir yan kanal olurdu.

## Bilinçli olarak yapılmayanlar

- **Tek "uyum puanı" yok.** Sonuçlar dağılım olarak raporlanır; 82/100 gibi bir sayı,
  eksik kanıtı başarı gibi gösterirdi.
- **Otomatik hukuki sonuç yok.** Kanıt tam olsa bile kural insan incelemesi istiyorsa
  sonuç `REVIEW_REQUIRED` olur.
- **Fail-open yok.** Politika yoksa, süresi dolduysa veya iptal edildiyse karar DENY.
- **Yeni bağımlılık yok.** Mevcut sanal ortam kullanıldı; tedarik zinciri yüzeyi
  genişletilmedi.
