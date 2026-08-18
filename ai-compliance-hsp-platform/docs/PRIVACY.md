# Gizlilik Notları

## Platformun kendisi hangi kişisel veriyi işliyor

| Veri | Amaç | Not |
|---|---|---|
| Kullanıcı adı, e-posta, ad-soyad | Kimlik doğrulama ve yetkilendirme | Kiracı kapsamlı |
| Parola özeti (Argon2id) | Kimlik doğrulama | Geri döndürülemez |
| Denetim olayları (aktör, eylem, zaman) | Hesap verebilirlik | Gizli alanlar düşürülür |
| Hak makbuzları (`ozne_id`) | Kişinin kendisi hakkındaki kararları görmesi | **Takma ad** kullanılmalı |

`ozne_id` alanına doğrudan kimlik (TCKN, e-posta) yazılmamalıdır; alan bir pseudonim
taşımak üzere tasarlandı. Bu bir sözleşme değil tasarım niyetidir — zorlayan doğrulama
Phase 4 kapsamındadır (**NOT_IMPLEMENTED**).

## Veri minimizasyonu

- Denetim ayrıntısında yasaklı alanlar maskelenmez, **düşürülür**: maskelenmiş bir parola
  bile uzunluk bilgisi sızdırır.
- Kural değerlendirmesi kişisel veri almaz; yalnızca özellik bayrakları ve kanıt
  anahtarları alır. Bir uyum taraması yapmak için kişisel veriye dokunmak gerekmez.
- Test ve demo verileri sentetiktir; gerçek kişisel veri kullanılmaz.

## Pseudonymization ile anonymization aynı şey değildir

Takma adlı `ozne_id` hâlâ kişisel veridir. Platform hiçbir yerde bunu anonimleştirme
olarak sunmaz; rapor ve arayüz metinlerinde de sunmamalıdır.

## Kişinin kendi kayıtlarına erişimi

`GET /api/v1/hsp/makbuzlar/{ozne_id}` bir insanın kendisi hakkında verilen tüm
kararları — izin verilenleri, reddedilenleri ve incelemeye düşenleri — gerekçesiyle
listeler. Bu, veri sahibi haklarının teknik karşılığının başlangıcıdır; tam DSR akışı
(kimlik doğrulama, süre, kanıt) Phase 4 kapsamındadır.

## Saklama

Saklama süreleri henüz kural paketine bağlanmadı (**NOT_IMPLEMENTED**, Phase 4). Denetim
ve makbuz kayıtları şu an süresizdir; bu, üretime geçmeden önce kapatılması gereken bir
açıktır ve `IMPLEMENTATION_PLAN.md` içinde izlenir.
