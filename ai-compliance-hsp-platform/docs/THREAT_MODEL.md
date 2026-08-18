# Tehdit Modeli (Phase 0 başlangıcı)

Kapsam: Phase 1-2 dikey dilimi. Her satır, karşılığı kodda olan bir önlemdir; olmayanlar
açıkça `NOT_IMPLEMENTED` yazar.

| # | Tehdit | Etki | Önlem | Durum |
|---|---|---|---|---|
| T1 | Denetim kaydının sonradan değiştirilmesi | Kanıt değeri kaybı | Hash zinciri + `/denetim/dogrula` | Kodda, testli |
| T2 | Kiracılar arası veri sızıntısı | Gizlilik ihlali | `kiraci_id` zorunlu + kapsam yardımcıları | Kodda |
| T3 | Kullanıcı/kiracı numaralandırma | Hedefli saldırı | Var/yok ayrımı yapmayan tek tip 401 | Kodda, testli |
| T4 | Kaba kuvvet parola denemesi | Hesap ele geçirme | 5 denemede 15 dakika kilit | Kodda |
| T5 | Sırların günlüğe düşmesi | Kimlik bilgisi sızıntısı | Denetimde yasaklı alan düşürme | Kodda, testli |
| T6 | Taslak kuralla üretilmiş "uyum" raporu | Yanlış güvence | Yalnızca APPROVED paket değerlendirilir | Kodda, testli |
| T7 | Makinenin beyan etmediği eylemi yapması | Yetki aşımı | Pasaport beyan denetimi → DENY | Kodda, testli |
| T8 | Yetenek belirtecinin tekrar kullanımı | Yetkisiz ikinci eylem | Tek kullanımlık, süreli, eyleme bağlı | Kodda, testli |
| T9 | Politika bulunamadığında sessiz geçiş | Sessiz yetki devri | Fail-closed varsayılan DENY | Kodda, testli |
| T10 | Başkasının politikasının kullanılması | Yetki karışması | Politika sahibi ile özne eşleşmesi | Kodda, testli |
| T11 | Pasaportun taklit edilmesi | Sahte makine kimliği | Kriptografik imza | **NOT_IMPLEMENTED** (Phase 8) |
| T12 | Belirteç deposunun süreç yeniden başlarken kaybı | Yetki durumu kaybı | Kalıcı depo | **NOT_IMPLEMENTED** (Phase 8) |
| T13 | Kural paketi dosyasının değiştirilmesi | Sahte kural | İçerik özeti + imzalı dağıtım | Özet var, imza **NOT_IMPLEMENTED** |
| T14 | JWT anahtarının zayıf olması | Belirteç sahteciliği | Üretimde ortam değişkeni zorunlu | Kodda |

## Güven sınırları

1. **İstemci ↔ API** — kimlik doğrulanmış, yetki kapılı, kiracı kapsamlı.
2. **API ↔ veritabanı** — veritabanına doğrudan erişen bir saldırgan kaydı
   değiştirebilir; zincir bunu gizlemez, görünür kılar.
3. **Makine ↔ HSP** — makine kendi yetkisini beyan eder ama kendi yetkisini
   genişletemez; beyan pasaporttadır, karar motordadır.

## Kapsam dışı (bu fazda)

Ağ seviyesi saldırılar, hizmet reddi, tedarik zinciri (Phase 3), dosya yükleme ve
sandbox (Phase 5), fiziksel güvenlik, yan kanal analizi.
