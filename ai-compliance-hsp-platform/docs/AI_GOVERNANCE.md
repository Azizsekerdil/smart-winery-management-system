# AI Yönetişimi

## Bu fazda ne var, ne yok

Phase 0-2 kapsamında **AI sağlayıcı entegrasyonu yoktur** ve iddia edilmez. AI gateway
Phase 6 kapsamındadır. Platformun bugünkü kararları tamamen deterministiktir: kural motoru
ve HSP motoru hiçbir dil modeli çağırmaz.

Bu bilinçli bir sıralamadır. Hak kararı veren bir katmanın çıktısı test edilebilir ve
tekrarlanabilir olmalıdır: aynı girdi her zaman aynı kararı üretir, bir modelin
sıcaklığına bağlı değildir. 18 HSP testi tam da bunu zorlar.

## Phase 6 için şimdiden bağlayıcı kurallar

- Yerel model önce denenir; buluta gitmek varsayılan değildir.
- Harici sağlayıcıya gitmeden önce **hangi kayıtların gideceği** listelenir ve onay
  alınır; onayın kendisi bir hak makbuzu üretir. Bugün mevcut şaraphane uygulamasında
  onay var ama kanıtı yok — kapatılacak açık budur.
- Sağlayıcı, bölge, saklama süresi ve alt işleyen bilgisi kayıt altına alınır; aktarım
  KVKK m.9 ve GDPR Art. 44-49 kurallarıyla ayrı ayrı değerlendirilir.
- Model çıktısı karar değil, karar desteğidir. Bir modelin ürettiği metin doğrudan
  `ALLOW` üretemez; en fazla bir insan incelemesini besler.
- Token kullanımı ve tahmini maliyet denetime yazılır.

## HSP ile ilişki

Bir AI ajanının insan üzerindeki yetkisi modelin yeteneğinden değil **pasaportundan**
gelir. Model ne kadar güçlü olursa olsun, beyan edilmemiş bir eylem `DENY` alır ve
beyan edilmiş bir eylem bile politikanın koşullarını sağlamak zorundadır.

Ajan yetkisi üç sınırla tutulur:

1. **Beyan** — makine ne yapabileceğini önceden söyler.
2. **Politika** — insan neye izin verdiğini söyler; varsayılan DENY.
3. **Belirteç** — izin tek eyleme, kısa süreye ve tek kullanıma bağlanır.

Finansal ve sözleşmesel eylemler ile fiziksel temas `GERI_ALINAMAZ_EYLEMLER` kümesinde
tutulur ve insan onayı olmadan hiçbir koşulda ALLOW almaz.
