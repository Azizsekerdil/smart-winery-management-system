import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { AlertTriangle, Download, HardDrive, Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import {
  BilgiKutusu,
  Bos,
  HataKutusu,
  Kart,
  Kip,
  SayfaBasligi,
  Yukleniyor,
} from '@/components/Ortak'
import { api, dosyaIndir, hataMesaji } from '@/lib/api'
import { sayi } from '@/lib/bicim'
import { useOturum } from '@/lib/store'

/**
 * Yedekleme — veritabanının tutarlı kopyasını alır.
 *
 * Geri yükleme bilerek YOKTUR: kullanıcının hazırladığı bir veritabanını
 * sisteme yüklemek doğrudan ayrıcalık yükseltme yoludur (saldırgan kendini
 * yönetici yapan bir dosya yükler). Geri yükleme yordamı SECURITY.md'de
 * belgelenmiştir ve uygulama kapalıyken yapılır.
 */

interface Yedek {
  ad: string
  tur: string
  boyut: number
  boyut_mb: number
  olusturma: string
}

interface Disk {
  dizin: string
  yedek_sayisi: number
  yedek_toplam_bayt: number
  disk_bos_bayt: number
  disk_toplam_bayt: number
}

function mb(bayt: number): string {
  return `${sayi(bayt / 1_048_576, 1)} MB`
}

function gb(bayt: number): string {
  return `${sayi(bayt / 1_073_741_824, 1)} GB`
}

export default function Yedekleme() {
  const yetkiVar = useOturum((s) => s.yetkiVar)
  const indirebilir = yetkiVar('backup:download')
  const qc = useQueryClient()

  const [hata, setHata] = useState('')
  const [yuklemeler, setYuklemeler] = useState(false)
  const [silinecek, setSilinecek] = useState<Yedek | null>(null)
  const [indirilen, setIndirilen] = useState('')

  const liste = useQuery({
    queryKey: ['/backups'],
    queryFn: async () =>
      (await api.get('/backups')).data as { yedekler: Yedek[]; disk: Disk },
    retry: false,
  })

  const yenile = () => qc.invalidateQueries({ queryKey: ['/backups'] })

  const alma = useMutation({
    mutationFn: async () => (await api.post('/backups', null, { params: { yuklemeler } })).data,
    onSuccess: () => {
      setHata('')
      yenile()
    },
    onError: (e) => setHata(hataMesaji(e)),
  })

  const silme = useMutation({
    mutationFn: async (ad: string) => (await api.delete(`/backups/${ad}`)).data,
    onSuccess: () => {
      setSilinecek(null)
      yenile()
    },
    onError: (e) => {
      setSilinecek(null)
      setHata(hataMesaji(e))
    },
  })

  const temizlik = useMutation({
    mutationFn: async () => (await api.post('/backups/temizle')).data,
    onSuccess: () => yenile(),
    onError: (e) => setHata(hataMesaji(e)),
  })

  async function indir(ad: string) {
    setHata('')
    setIndirilen(ad)
    try {
      await dosyaIndir(`/backups/indir/${ad}`)
    } catch (err) {
      setHata(hataMesaji(err))
    } finally {
      setIndirilen('')
    }
  }

  const disk = liste.data?.disk
  const yedekler = liste.data?.yedekler ?? []

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Yedekleme"
        aciklama="Veritabanının tutarlı kopyası · WAL kipinde bile eksiksiz"
        eylemler={
          <>
            <label className="flex items-center gap-1.5 text-xs">
              <input
                type="checkbox"
                checked={yuklemeler}
                onChange={(e) => setYuklemeler(e.target.checked)}
              />
              Belgeleri de arşivle
            </label>
            <button
              type="button"
              className="dugme dugme-birincil"
              disabled={alma.isPending}
              onClick={() => alma.mutate()}
            >
              <Plus className="h-4 w-4" />
              {alma.isPending ? 'Yedek alınıyor…' : 'Yedek al'}
            </button>
          </>
        }
      />

      {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

      <BilgiKutusu>
        Yedek dosyası <strong>tüm veritabanının kopyasıdır</strong>: parola özetleri,
        şifreli API anahtarları ve denetim günlüğü içerir. Bu nedenle indirme ayrı bir
        yetkiye bağlıdır ve her indirme denetim günlüğüne kaydedilir.
        <br />
        Yedekleri düzenli olarak <strong>farklı bir fiziksel ortama</strong> kopyalayın;
        aynı diskteki yedek, disk arızasında birlikte kaybolur.
      </BilgiKutusu>

      {/* --------------------------------------------------------- disk durumu */}
      {disk && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="kart p-4">
            <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
              Yedek sayısı
            </p>
            <p className="mt-1 text-xl font-semibold">{disk.yedek_sayisi}</p>
          </div>
          <div className="kart p-4">
            <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
              Yedeklerin boyutu
            </p>
            <p className="mt-1 text-xl font-semibold">{mb(disk.yedek_toplam_bayt)}</p>
          </div>
          <div className="kart p-4">
            <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
              Boş disk alanı
            </p>
            <p className="mt-1 text-xl font-semibold">{gb(disk.disk_bos_bayt)}</p>
            {disk.disk_bos_bayt < 1_073_741_824 && (
              <p className="mt-0.5 flex items-center gap-1 text-[11px] text-red-600 dark:text-red-400">
                <AlertTriangle className="h-3 w-3" /> Disk alanı azalıyor
              </p>
            )}
          </div>
          <div className="kart p-4">
            <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
              Konum
            </p>
            <p
              className="mt-1 break-all font-mono text-[11px]"
              style={{ color: 'var(--metin-2)' }}
            >
              {disk.dizin}
            </p>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- liste */}
      <Kart
        baslik={
          <span className="flex items-center gap-1.5">
            <HardDrive className="h-4 w-4" /> Yedekler
          </span>
        }
        aciklama="En yeniden eskiye"
        sag={
          <button
            type="button"
            className="dugme dugme-ikincil"
            disabled={temizlik.isPending || yedekler.length === 0}
            onClick={() => temizlik.mutate()}
            title="Saklama politikasına göre eskileri sil"
          >
            Eskileri temizle
          </button>
        }
        govdeSinif="p-0"
      >
        {liste.isLoading ? (
          <Yukleniyor />
        ) : yedekler.length === 0 ? (
          <Bos
            metin="Henüz yedek alınmamış."
            ipucu="Üretim verisi girmeye başlamadan önce ilk yedeği alın."
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Dosya</th>
                  <th>Tür</th>
                  <th className="text-right">Boyut</th>
                  <th>Oluşturma</th>
                  <th className="text-right">İşlem</th>
                </tr>
              </thead>
              <tbody>
                {yedekler.map((y) => (
                  <tr key={y.ad}>
                    <td className="font-mono text-xs">{y.ad}</td>
                    <td>{y.tur === 'veritabani' ? 'Veritabanı' : 'Belgeler'}</td>
                    <td className="text-right">{y.boyut_mb} MB</td>
                    <td>{y.olusturma.replace('T', ' ').slice(0, 16)}</td>
                    <td className="text-right">
                      <div className="flex justify-end gap-1">
                        {indirebilir && (
                          <button
                            type="button"
                            className="dugme dugme-ikincil px-2 py-1"
                            disabled={indirilen === y.ad}
                            onClick={() => indir(y.ad)}
                            title="İndir"
                          >
                            <Download className="h-4 w-4" />
                          </button>
                        )}
                        <button
                          type="button"
                          className="dugme dugme-ikincil px-2 py-1"
                          onClick={() => setSilinecek(y)}
                          title="Sil"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Kart>

      {!indirebilir && (
        <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
          Yedek dosyasını indirme yetkiniz yok. Yedekler sunucuda saklanır; indirme
          yetkisi sistem yöneticisindedir.
        </p>
      )}

      <Kip
        acik={silinecek !== null}
        baslik="Yedeği sil"
        onKapat={() => setSilinecek(null)}
      >
        <p className="text-sm">
          <span className="font-mono">{silinecek?.ad}</span> kalıcı olarak silinecek.
          Bu işlem geri alınamaz.
        </p>
        <div className="mt-4 flex justify-end gap-2">
          <button type="button" className="dugme dugme-ikincil" onClick={() => setSilinecek(null)}>
            Vazgeç
          </button>
          <button
            type="button"
            className="dugme dugme-tehlike"
            disabled={silme.isPending}
            onClick={() => silinecek && silme.mutate(silinecek.ad)}
          >
            Sil
          </button>
        </div>
      </Kip>
    </div>
  )
}
