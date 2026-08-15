/**
 * Hafif çeviri katmanı.
 *
 * Varsayılan dil Türkçe'dir. İngilizce sözlük iskeleti hazırdır; yeni bir dil
 * eklemek için `SOZLUKLER` içine anahtar/değer haritası eklemek yeterlidir.
 * (Harici i18n kütüphanesi bilinçli olarak eklenmedi: tek bağımlılık daha az,
 * lisans yüzeyi daha küçük, ihtiyaç bu ölçekte fazlasıyla karşılanıyor.)
 */
import { useAyarlar } from './store'

type Sozluk = Record<string, string>

const TR: Sozluk = {
  'app.ad': 'Akıllı Şaraphane Yönetim Sistemi',
  'app.kisa': 'Şaraphane',
  'genel.kaydet': 'Kaydet',
  'genel.iptal': 'İptal',
  'genel.sil': 'Sil',
  'genel.duzenle': 'Düzenle',
  'genel.yeni': 'Yeni',
  'genel.ara': 'Ara…',
  'genel.yukleniyor': 'Yükleniyor…',
  'genel.kayityok': 'Kayıt bulunamadı.',
  'genel.hata': 'Hata',
  'genel.kapat': 'Kapat',
  'genel.onayla': 'Onayla',
  'genel.reddet': 'Reddet',
  'genel.detay': 'Detay',
  'genel.geri': 'Geri',
  'genel.toplam': 'Toplam',
  'giris.baslik': 'Oturum Aç',
  'giris.kullanici': 'Kullanıcı adı veya e-posta',
  'giris.parola': 'Parola',
  'giris.gonder': 'Giriş yap',
  'menu.pano': 'Kontrol Paneli',
  'menu.bag': 'Bağ ve Üzüm Kabulü',
  'menu.parti': 'Partiler',
  'menu.tank': 'Tanklar',
  'menu.fermantasyon': 'Fermantasyon',
  'menu.lab': 'Laboratuvar',
  'menu.recete': 'Reçete ve Kupaj',
  'menu.fici': 'Fıçı ve Mahzen',
  'menu.siseleme': 'Şişeleme',
  'menu.stok': 'Stok ve Sevkiyat',
  'menu.bakim': 'Bakım ve Temizlik',
  'menu.rapor': 'Raporlar',
  'menu.istatistik': 'İstatistikler',
  'menu.yedekleme': 'Yedekleme',
  'menu.ai': 'Yapay Zekâ Merkezi',
  'menu.terminal': 'AI Terminali',
  'menu.denetim': 'Denetim Günlüğü',
  'menu.kullanici': 'Kullanıcılar',
  'menu.ayarlar': 'Ayarlar',
}

const EN: Sozluk = {
  'app.ad': 'Smart Winery Management System',
  'app.kisa': 'Winery',
  'genel.kaydet': 'Save',
  'genel.iptal': 'Cancel',
  'genel.sil': 'Delete',
  'genel.duzenle': 'Edit',
  'genel.yeni': 'New',
  'genel.ara': 'Search…',
  'genel.yukleniyor': 'Loading…',
  'genel.kayityok': 'No records found.',
  'genel.hata': 'Error',
  'genel.kapat': 'Close',
  'genel.onayla': 'Approve',
  'genel.reddet': 'Reject',
  'genel.detay': 'Details',
  'genel.geri': 'Back',
  'genel.toplam': 'Total',
  'giris.baslik': 'Sign In',
  'giris.kullanici': 'Username or e-mail',
  'giris.parola': 'Password',
  'giris.gonder': 'Sign in',
  'menu.pano': 'Dashboard',
  'menu.bag': 'Vineyard & Intake',
  'menu.parti': 'Lots',
  'menu.tank': 'Tanks',
  'menu.fermantasyon': 'Fermentation',
  'menu.lab': 'Laboratory',
  'menu.recete': 'Recipes & Blending',
  'menu.fici': 'Barrels & Cellar',
  'menu.siseleme': 'Bottling',
  'menu.stok': 'Inventory & Shipping',
  'menu.bakim': 'Maintenance',
  'menu.rapor': 'Reports',
  'menu.istatistik': 'Statistics',
  'menu.yedekleme': 'Backup',
  'menu.ai': 'AI Center',
  'menu.terminal': 'AI Terminal',
  'menu.denetim': 'Audit Log',
  'menu.kullanici': 'Users',
  'menu.ayarlar': 'Settings',
}

const SOZLUKLER: Record<string, Sozluk> = { tr: TR, en: EN }

export function ceviri(anahtar: string, dil?: string): string {
  const aktif = dil ?? useAyarlar.getState().dil
  return SOZLUKLER[aktif]?.[anahtar] ?? TR[anahtar] ?? anahtar
}

/** Bileşenlerde kullanım: `const t = useCeviri()` */
export function useCeviri() {
  const dil = useAyarlar((s) => s.dil)
  return (anahtar: string) => ceviri(anahtar, dil)
}
