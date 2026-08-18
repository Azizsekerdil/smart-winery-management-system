# HSP İncelemesi — Akıllı Şaraphane Yönetim Sistemi

Human Sovereignty Protocol'ün tek sorusu: **bu makine bu insana ne yapmaya yetkili?**
Aşağıda mevcut ürün üç alan (KNOW / DECIDE / ACT) üzerinden incelenmiştir.

## KNOW — sistem insan hakkında ne öğreniyor?

| Öğrenilen | Değerlendirme |
|---|---|
| Kimlik, rol, departman | Meşru; iş yürütmek için gerekli |
| Giriş denemeleri, IP, oturum izleri | Meşru; ancak **saklama süresi tanımsız** |
| Eğitim sınav sonuçları ve deneme sayısı | Personel performans verisi — amaç sınırlaması gerekir |
| AI istekleri ve prompt içerikleri | Prompt kullanıcı hakkında dolaylı veri taşıyabilir |

**Bulgu:** Öğrenme yüzeyi dar ve savunulabilir. Eksik olan, öğrenilenin ne
kadar süreyle tutulacağı ve hangi amaçla kullanılabileceğinin makinece
uygulanabilir biçimde yazılı olması.

## DECIDE — insan hakkında hangi karar veriliyor?

| Karar | Etki | Not |
|---|---|---|
| Yetki reddi (RBAC) | Erişim engeli | Kural tabanlı, açıklanabilir, denetleniyor |
| Hesap kilitleme (5 hatalı deneme) | Geçici erişim kaybı | Otomatik; süre sınırlı ve geri döner |
| AI risk/kalite puanı | Üretim kararına girdi | **Ürün hakkında**, kişi hakkında değil |
| Eğitim "geçti/kaldı" | Personel değerlendirmesi | Kişi hakkında otomatik değerlendirme |

**Bulgu:** Kişi hakkında hukuki sonuç doğuran tamamen otomatik karar yok.
Eğitim sonucu sınırdadır: tek başına idari işleme dayanak yapılırsa GDPR
Art. 22 / KVKK tartışması başlar. Platformun `gdpr.art22.automated_decision`
kuralı bu noktayı işaretler.

## ACT — insanın dünyasında ne yapılıyor?

| Eylem | Geri alınabilir mi | Not |
|---|---|---|
| Kayıt oluşturma/güncelleme | Evet | Denetim günlüğüne yazılıyor |
| AI terminali ile kod değişikliği | Evet (Git kontrol noktası) | Plan → onay → diff zinciri var |
| Yedek indirme | — | Ayrı yetki; her indirme denetleniyor |
| Fiziksel eylem (robot, cihaz) | — | **Yok** — bu ürün fiziksel dünyaya dokunmuyor |

**Bulgu:** ACT yüzeyi dar ve insan onayına bağlı. Şaraphane, HSP'nin en riskli
alanını (fiziksel/geri alınamaz eylem) hiç kullanmıyor; bu yüzden iyi bir
**P0-P1 pilot** adayı, ama HSP'nin robotik/nöro taraflarını sınamaz.

## Katmanlı uygulama önerisi (prompt §32)

| Öncelik | Şaraphane için karşılığı | Durum |
|---|---|---|
| P0 | Secrets, kimlik, kiracı izolasyonu, kritik yetkiler | Büyük ölçüde **var** |
| P1 | Gizlilik, AI gateway, sınıflandırma, denetim, rıza, insan onayı | Kısmen var — **makbuz eksik** |
| P2 | Ajan yetkisi, hak makbuzu, veri soyağacı, ileri politikalar | Platform bunu getiriyor |
| P3 | Robotik, dijital ikiz, bilişsel güvenlik duvarı, post-kuantum | Bu ürün için **gereksiz** |

Şaraphaneye bütün araştırma özelliklerini eklemek doğru değildir; prompt da
bunu yasaklıyor. Doğru entegrasyon P1-P2 ile sınırlıdır.

## Somut ilk entegrasyon (öneri, henüz uygulanmadı)

1. Şaraphanenin harici AI paylaşımı, platformun `/api/v1/hsp/karar` uç noktasını
   çağırsın; onay ekranı kararın **gerekçesini** göstersin.
2. Onay sonucunda bir **hak makbuzu** yazılsın: hangi partiler, hangi sağlayıcı,
   hangi amaç. Bugün onay var ama kanıtı yok.
3. Eğitim "kaldı" sonucu idari işleme bağlanacaksa DECIDE alanında REVIEW
   üretsin — otomatik sonuç insan incelemesi olmadan kullanılmasın.
