/**
 * Türkçe biçimlendirme yardımcıları.
 *
 * Tüm fonksiyonlar `unknown` kabul eder: API'den gelen gevşek tipli alanları
 * (Record<string, unknown>) sayfalarda tek tek dönüştürmek yerine burada güvenli
 * biçimde ele alırız. Geçersiz/boş değerler her zaman "—" döner.
 */

const SAYI = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 2 })
const SAYI0 = new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 0 })
const PARA = new Intl.NumberFormat('tr-TR', {
  style: 'currency',
  currency: 'TRY',
  maximumFractionDigits: 2,
})
const TARIH = new Intl.DateTimeFormat('tr-TR', { dateStyle: 'medium' })
const TARIH_SAAT = new Intl.DateTimeFormat('tr-TR', {
  dateStyle: 'medium',
  timeStyle: 'short',
})

const YOK = '—'

function sayiyaCevir(deger: unknown): number | null {
  if (deger === null || deger === undefined || deger === '') return null
  const n = typeof deger === 'number' ? deger : Number(deger)
  return Number.isFinite(n) ? n : null
}

function tariheCevir(deger: unknown): Date | null {
  if (!deger) return null
  const d = deger instanceof Date ? deger : new Date(String(deger))
  return Number.isNaN(d.getTime()) ? null : d
}

export function sayi(deger: unknown, basamak = 2): string {
  const n = sayiyaCevir(deger)
  if (n === null) return YOK
  if (basamak === 0) return SAYI0.format(n)
  if (basamak === 2) return SAYI.format(n)
  return new Intl.NumberFormat('tr-TR', { maximumFractionDigits: basamak }).format(n)
}

export function para(deger: unknown): string {
  const n = sayiyaCevir(deger)
  return n === null ? YOK : PARA.format(n)
}

export function tarih(deger: unknown): string {
  const d = tariheCevir(deger)
  return d ? TARIH.format(d) : YOK
}

export function tarihSaat(deger: unknown): string {
  const d = tariheCevir(deger)
  return d ? TARIH_SAAT.format(d) : YOK
}

export function goreliZaman(deger: unknown): string {
  const d = tariheCevir(deger)
  if (!d) return YOK
  const fark = (Date.now() - d.getTime()) / 1000
  if (fark < 60) return 'az önce'
  if (fark < 3600) return `${Math.floor(fark / 60)} dk önce`
  if (fark < 86400) return `${Math.floor(fark / 3600)} sa önce`
  if (fark < 2592000) return `${Math.floor(fark / 86400)} gün önce`
  return tarih(d)
}

export function yuzde(deger: unknown, basamak = 1): string {
  const n = sayiyaCevir(deger)
  return n === null ? YOK : `%${n.toFixed(basamak)}`
}

/** snake_case veya kebab-case kodu okunabilir başlığa çevirir. */
export function baslikYap(deger: unknown): string {
  if (!deger) return YOK
  return String(deger)
    .replace(/[_-]/g, ' ')
    .replace(/\b\p{L}/gu, (c) => c.toLocaleUpperCase('tr-TR'))
}

// ------------------------------------------------------------- etiket haritaları
export const ASAMA_ETIKET: Record<string, string> = {
  uzum_kabul: 'Üzüm kabul',
  sira: 'Şıra',
  fermantasyon: 'Fermantasyon',
  malolaktik: 'Malolaktik',
  dinlendirme: 'Dinlendirme',
  olgunlastirma: 'Olgunlaştırma',
  kupaj: 'Kupaj',
  stabilizasyon: 'Stabilizasyon',
  siseleme: 'Şişeleme',
  tamamlandi: 'Tamamlandı',
}

export const DURUM_ETIKET: Record<string, string> = {
  aktif: 'Aktif',
  beklemede: 'Beklemede',
  karantina: 'Karantina',
  kapandi: 'Kapandı',
  iptal: 'İptal',
  bos: 'Boş',
  dolu: 'Dolu',
  kismen_dolu: 'Kısmen dolu',
  temizlikte: 'Temizlikte',
  bakimda: 'Bakımda',
  devre_disi: 'Devre dışı',
  planlandi: 'Planlandı',
  hazirlik: 'Hazırlık',
  devam_ediyor: 'Devam ediyor',
  durakladi: 'Duraklandı',
  bekliyor: 'Bekliyor',
  onaylandi: 'Onaylandı',
  reddedildi: 'Reddedildi',
  taslak: 'Taslak',
  senaryo: 'Senaryo',
  onay_bekliyor: 'Onay bekliyor',
  uygulandi: 'Uygulandı',
  arsiv: 'Arşiv',
  sevk_edildi: 'Sevk edildi',
  teslim_edildi: 'Teslim edildi',
  hazirlaniyor: 'Hazırlanıyor',
  teslim_alindi: 'Teslim alındı',
  kismen_teslim: 'Kısmen teslim',
  siparis_verildi: 'Sipariş verildi',
  calisiyor: 'Çalışıyor',
  arizali: 'Arızalı',
  onarimda: 'Onarımda',
  emekli: 'Emekli',
  acik: 'Açık',
  okundu: 'Okundu',
  cozuldu: 'Çözüldü',
  yoksayildi: 'Yoksayıldı',
  // AI terminal görev durumları
  plan_hazir: 'Plan hazır',
  calisiyor_gorev: 'Çalışıyor',
  test_ediliyor: 'Test ediliyor',
  basarili: 'Başarılı',
  basarisiz: 'Başarısız',
  geri_alindi: 'Geri alındı',
  // Denetim eylemleri
  olustur: 'Oluştur',
  guncelle: 'Güncelle',
  sil: 'Sil',
  giris: 'Giriş',
  cikis: 'Çıkış',
  giris_basarisiz: 'Başarısız giriş',
  onay: 'Onay',
  red: 'Red',
  disa_aktar: 'Dışa aktar',
  ai_istek: 'AI isteği',
  ai_oneri: 'AI önerisi',
  terminal_komut: 'Terminal komutu',
  terminal_onay: 'Terminal onayı',
  terminal_red: 'Terminal reddi',
  terminal_geri_al: 'Terminal geri alma',
  ayar_degisikligi: 'Ayar değişikliği',
  izinsiz_erisim: 'İzinsiz erişim',
  // Stok hareketleri
  uretim_tuketim: 'Üretim tüketimi',
  uretim_giris: 'Üretim girişi',
  transfer: 'Transfer',
  sayim: 'Sayım',
  fire: 'Fire',
  iade: 'İade',
  // Bakım
  periyodik: 'Periyodik',
  ariza: 'Arıza',
  kalibrasyon: 'Kalibrasyon',
  cip: 'CIP',
  temizlik: 'Temizlik',
  // Fıçı / meşe
  fransiz: 'Fransız',
  amerikan: 'Amerikan',
  macar: 'Macar',
  kafkas: 'Kafkas',
  slavonya: 'Slavonya',
  hafif: 'Hafif',
  orta_plus: 'Orta+',
  agir: 'Ağır',
  paslanmaz_celik: 'Paslanmaz çelik',
  beton: 'Beton',
  ahsap: 'Ahşap',
  amfora: 'Amfora',
  fiberglas: 'Fiberglas',
  // Ekipman
  pompa: 'Pompa',
  pres: 'Pres',
  siseleme_hatti: 'Şişeleme hattı',
  sogutma: 'Soğutma',
  filtre: 'Filtre',
  sap_ayirici: 'Sap ayırıcı',
  tank: 'Tank',
  diger: 'Diğer',
  // Stok kategorileri
  hammadde: 'Hammadde',
  katki: 'Katkı',
  sarf: 'Sarf malzemesi',
  ambalaj: 'Ambalaj',
  bitmis_urun: 'Bitmiş ürün',
  yedek_parca: 'Yedek parça',
  // Fermantasyon
  alkol: 'Alkol',
  ikincil: 'İkincil',
  // Numune
  rutin: 'Rutin',
  kontrol: 'Kontrol',
}

export const SARAP_TIPI: Record<string, string> = {
  kirmizi: 'Kırmızı',
  beyaz: 'Beyaz',
  rose: 'Roze',
  kopuklu: 'Köpüklü',
  tatli: 'Tatlı',
}

export const SEVIYE_RENK: Record<string, string> = {
  kritik: 'bg-red-500/15 text-red-600 dark:text-red-400',
  uyari: 'bg-amber-500/15 text-amber-700 dark:text-amber-400',
  bilgi: 'bg-sky-500/15 text-sky-700 dark:text-sky-400',
  dusuk: 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400',
  orta: 'bg-amber-500/15 text-amber-700 dark:text-amber-400',
  yuksek: 'bg-orange-500/15 text-orange-700 dark:text-orange-400',
  engellendi: 'bg-red-500/15 text-red-600 dark:text-red-400',
}

export function etiket(deger: unknown): string {
  if (deger === null || deger === undefined || deger === '') return YOK
  const anahtar = String(deger)
  return (
    DURUM_ETIKET[anahtar] ??
    ASAMA_ETIKET[anahtar] ??
    SARAP_TIPI[anahtar] ??
    baslikYap(anahtar)
  )
}

/** Bilinmeyen bir değeri güvenli metne çevirir (React çocuğu olarak kullanılabilir). */
export function metin(deger: unknown, varsayilan = YOK): string {
  if (deger === null || deger === undefined || deger === '') return varsayilan
  return String(deger)
}
