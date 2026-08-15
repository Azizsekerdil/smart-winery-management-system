/**
 * Eğitim modülü içeriği (Türkçe + İngilizce).
 *
 * İçerik burada tutulur, sunucuda değil: uygulamayla birlikte gelir, sürüm
 * kontrollüdür ve çevrimdışı çalışır. Sunucuda yalnızca kimin neyi
 * tamamladığı saklanır (`/api/v1/training/progress`).
 *
 * Yeni modül eklerken: `kod` benzersiz ve kebab-case olmalı; `roller` boş
 * bırakılırsa modül herkese gösterilir; `adimlar[].ekran` gerçek bir uygulama
 * yolu olmalıdır (kullanıcı oradan doğrudan ekrana geçer).
 */
import type { EgitimModulu } from './egitim-tip'

export const MODULLER: EgitimModulu[] = []
