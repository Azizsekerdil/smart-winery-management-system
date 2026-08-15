import { useQuery, useQueryClient } from '@tanstack/react-query'
import clsx from 'clsx'
import { ArrowRightLeft, Sparkles } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { Alan, HataKutusu, Ilerleme, Kart, Kip, Rozet, SayfaBasligi, Yukleniyor } from '@/components/Ortak'
import { Tablo } from '@/components/Tablo'
import { api, hataMesaji } from '@/lib/api'
import { etiket, sayi, tarihSaat } from '@/lib/bicim'
import { useListe, useSecenekler } from '@/lib/hooks'
import { useOturum } from '@/lib/store'

interface Tank {
  id: number
  code: string
  tank_type: string
  capacity_l: number
  current_volume_l: number
  fill_percent: number
  free_capacity_l: number
  status: string
  cleaning_status: string
  temperature_c: number | null
  target_temperature_c: number | null
  zone: string | null
  location: string | null
  current_lot_code: string | null
  last_cleaned_at: string | null
}

export default function Tanklar() {
  const [gorunum, setGorunum] = useState<'yerlesim' | 'liste'>('yerlesim')
  const [transferAcik, setTransferAcik] = useState(false)
  const [hata, setHata] = useState('')
  const istemci = useQueryClient()
  const yetkiVar = useOturum((s) => s.yetkiVar)

  const yerlesim = useQuery({
    queryKey: ['/tanks/layout/map'],
    queryFn: async () =>
      (await api.get('/tanks/layout/map')).data as {
        zones: { name: string; tanks: Tank[] }[]
        total_capacity_l: number
        total_volume_l: number
      },
  })

  const liste = useListe<Tank>('/tanks', {}, { etkin: gorunum === 'liste' })
  const tankSecenek = useSecenekler('/tanks', 'code')
  const partiSecenek = useSecenekler('/lots', 'code')

  const [form, setForm] = useState({
    lot_id: '',
    from_tank_id: '',
    to_tank_id: '',
    volume_l: '',
    loss_l: '0',
    transfer_type: 'tank_arasi',
    notes: '',
  })

  async function transferYap(e: FormEvent) {
    e.preventDefault()
    setHata('')
    try {
      await api.post('/transfers', {
        lot_id: Number(form.lot_id),
        from_tank_id: form.from_tank_id ? Number(form.from_tank_id) : undefined,
        to_tank_id: form.to_tank_id ? Number(form.to_tank_id) : undefined,
        volume_l: Number(form.volume_l),
        loss_l: Number(form.loss_l || 0),
        transfer_type: form.transfer_type,
        notes: form.notes || undefined,
      })
      setTransferAcik(false)
      void istemci.invalidateQueries({ queryKey: ['/tanks/layout/map'] })
      void istemci.invalidateQueries({ queryKey: ['/tanks'] })
      void istemci.invalidateQueries({ queryKey: ['/lots'] })
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  const dolulukOrani = yerlesim.data
    ? (yerlesim.data.total_volume_l / Math.max(1, yerlesim.data.total_capacity_l)) * 100
    : 0

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Tanklar"
        aciklama={
          yerlesim.data
            ? `Toplam ${sayi(yerlesim.data.total_volume_l, 0)} / ${sayi(yerlesim.data.total_capacity_l, 0)} L · doluluk %${dolulukOrani.toFixed(1)}`
            : undefined
        }
        eylemler={
          <>
            <div className="flex rounded-lg border" style={{ borderColor: 'var(--kenar)' }}>
              {(['yerlesim', 'liste'] as const).map((g) => (
                <button
                  key={g}
                  type="button"
                  onClick={() => setGorunum(g)}
                  className={clsx(
                    'px-3 py-1.5 text-xs first:rounded-l-lg last:rounded-r-lg',
                    gorunum === g ? 'bg-[var(--vurgu)] text-[var(--vurgu-yazi)]' : '',
                  )}
                >
                  {g === 'yerlesim' ? 'Yerleşim' : 'Liste'}
                </button>
              ))}
            </div>
            {yetkiVar('tank:transfer') && (
              <button type="button" className="dugme dugme-birincil" onClick={() => setTransferAcik(true)}>
                <ArrowRightLeft className="h-4 w-4" /> Transfer
              </button>
            )}
          </>
        }
      />

      {gorunum === 'yerlesim' ? (
        yerlesim.isLoading ? (
          <Yukleniyor />
        ) : (
          <div className="space-y-5">
            {yerlesim.data?.zones.map((bolge) => (
              <Kart key={bolge.name} baslik={bolge.name} aciklama={`${bolge.tanks.length} tank`}>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5 xl:grid-cols-6">
                  {bolge.tanks.map((t) => {
                    const sicaklikSapma =
                      t.temperature_c !== null &&
                      t.target_temperature_c !== null &&
                      Math.abs(t.temperature_c - t.target_temperature_c) > 3
                    return (
                      <div
                        key={t.id}
                        className={clsx(
                          'rounded-lg border p-3 transition-shadow hover:shadow-md',
                          sicaklikSapma && 'border-amber-500/50',
                        )}
                        style={{ borderColor: sicaklikSapma ? undefined : 'var(--kenar)' }}
                      >
                        <div className="mb-1 flex items-center justify-between">
                          <span className="font-medium">{t.code}</span>
                          <Rozet seviye={t.status === 'bos' ? 'dusuk' : t.status === 'dolu' ? 'orta' : undefined}>
                            {etiket(t.status)}
                          </Rozet>
                        </div>
                        <p className="mb-2 truncate text-[11px]" style={{ color: 'var(--metin-2)' }}>
                          {t.current_lot_code ?? etiket(t.tank_type)}
                        </p>
                        {/* Görsel tank: dikey doluluk */}
                        <div
                          className="relative mx-auto mb-2 h-20 w-12 overflow-hidden rounded-b-lg rounded-t border-2"
                          style={{ borderColor: 'var(--kenar)' }}
                          title={`${t.fill_percent}% dolu`}
                        >
                          <div
                            className="absolute bottom-0 w-full transition-all"
                            style={{
                              height: `${Math.min(100, t.fill_percent)}%`,
                              background:
                                'linear-gradient(180deg, rgba(151,31,72,0.85), rgba(92,26,43,0.95))',
                            }}
                          />
                          <span className="absolute inset-0 grid place-items-center text-[10px] font-semibold text-white mix-blend-difference">
                            %{t.fill_percent.toFixed(0)}
                          </span>
                        </div>
                        <p className="text-center text-[11px] tabular-nums" style={{ color: 'var(--metin-2)' }}>
                          {sayi(t.current_volume_l, 0)}/{sayi(t.capacity_l, 0)} L
                        </p>
                        {t.temperature_c !== null && (
                          <p
                            className={clsx(
                              'mt-0.5 text-center text-[11px] tabular-nums',
                              sicaklikSapma && 'font-semibold text-amber-600 dark:text-amber-400',
                            )}
                          >
                            {sayi(t.temperature_c, 1)} °C
                            {t.target_temperature_c !== null && ` / ${sayi(t.target_temperature_c, 1)}`}
                          </p>
                        )}
                      </div>
                    )
                  })}
                </div>
              </Kart>
            ))}
          </div>
        )
      ) : (
        <Tablo
          sutunlar={[
            { anahtar: 'code', baslik: 'Kod', genislik: '110px' },
            { anahtar: 'tank_type', baslik: 'Tip', hucre: (r) => etiket(r.tank_type) },
            { anahtar: 'capacity_l', baslik: 'Kapasite (L)', sagaYasli: true, hucre: (r) => sayi(r.capacity_l, 0) },
            { anahtar: 'current_volume_l', baslik: 'Dolu (L)', sagaYasli: true, hucre: (r) => sayi(r.current_volume_l, 0) },
            {
              anahtar: 'fill_percent',
              baslik: 'Doluluk',
              genislik: '140px',
              hucre: (r) => (
                <div className="flex items-center gap-2">
                  <Ilerleme deger={r.fill_percent} />
                  <span className="w-10 text-right text-xs tabular-nums">%{r.fill_percent.toFixed(0)}</span>
                </div>
              ),
            },
            { anahtar: 'status', baslik: 'Durum', hucre: (r) => <Rozet>{etiket(r.status)}</Rozet> },
            { anahtar: 'cleaning_status', baslik: 'Temizlik', gizleKucuk: true, hucre: (r) => etiket(r.cleaning_status) },
            { anahtar: 'current_lot_code', baslik: 'Parti', hucre: (r) => r.current_lot_code ?? '—' },
            { anahtar: 'zone', baslik: 'Bölge', gizleKucuk: true, hucre: (r) => r.zone ?? r.location ?? '—' },
            {
              anahtar: 'last_cleaned_at',
              baslik: 'Son temizlik',
              gizleKucuk: true,
              hucre: (r) => tarihSaat(r.last_cleaned_at),
            },
          ]}
          satirlar={liste.satirlar}
          yukleniyor={liste.isLoading}
          toplam={liste.toplam}
          sayfa={liste.sayfa}
          sayfaBoyu={liste.sayfaBoyu}
          onSayfa={liste.setSayfa}
          arama={liste.arama}
          onArama={liste.setArama}
          bosMetin="Tank kaydı yok."
        />
      )}

      <Kart
        baslik={
          <span className="flex items-center gap-1.5">
            <Sparkles className="h-4 w-4" style={{ color: 'var(--vurgu)' }} /> İpucu
          </span>
        }
      >
        <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
          Transfer sırasında sistem kaynak tankta yeterli hacim, hedef tankta yeterli boş kapasite ve
          temizlik durumunu otomatik denetler. Kirli bir tanka dolum yapılamaz; önce temizlik kaydı
          girilmelidir.
        </p>
      </Kart>

      <Kip acik={transferAcik} baslik="Tank transferi" onKapat={() => setTransferAcik(false)}>
        <form onSubmit={transferYap} className="space-y-4">
          {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

          <Alan etiket="Parti" gerekli>
            <select
              className="girdi"
              value={form.lot_id}
              onChange={(e) => setForm({ ...form, lot_id: e.target.value })}
              required
            >
              <option value="">Seçiniz…</option>
              {partiSecenek.data?.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.ad} — {String(p.ham.name)} ({sayi(Number(p.ham.volume_l), 0)} L)
                </option>
              ))}
            </select>
          </Alan>

          <Alan etiket="İşlem türü">
            <select
              className="girdi"
              value={form.transfer_type}
              onChange={(e) => setForm({ ...form, transfer_type: e.target.value })}
            >
              <option value="dolum">Dolum (tanka al)</option>
              <option value="tank_arasi">Tanklar arası transfer</option>
              <option value="aktarma">Aktarma (racking)</option>
              <option value="bosaltim">Boşaltım</option>
            </select>
          </Alan>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Kaynak tank" ipucu="Dolumda boş bırakın">
              <select
                className="girdi"
                value={form.from_tank_id}
                onChange={(e) => setForm({ ...form, from_tank_id: e.target.value })}
              >
                <option value="">—</option>
                {tankSecenek.data?.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.ad} ({sayi(Number(t.ham.current_volume_l), 0)} L dolu)
                  </option>
                ))}
              </select>
            </Alan>
            <Alan etiket="Hedef tank" ipucu="Boşaltımda boş bırakın">
              <select
                className="girdi"
                value={form.to_tank_id}
                onChange={(e) => setForm({ ...form, to_tank_id: e.target.value })}
              >
                <option value="">—</option>
                {tankSecenek.data?.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.ad} ({sayi(Number(t.ham.free_capacity_l), 0)} L boş)
                  </option>
                ))}
              </select>
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Hacim (L)" gerekli>
              <input
                className="girdi"
                type="number"
                step="0.1"
                min="0.1"
                value={form.volume_l}
                onChange={(e) => setForm({ ...form, volume_l: e.target.value })}
                required
              />
            </Alan>
            <Alan etiket="Fire (L)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                min="0"
                value={form.loss_l}
                onChange={(e) => setForm({ ...form, loss_l: e.target.value })}
              />
            </Alan>
          </div>

          <Alan etiket="Not">
            <input
              className="girdi"
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
            />
          </Alan>

          <div className="flex justify-end gap-2">
            <button type="button" className="dugme dugme-ikincil" onClick={() => setTransferAcik(false)}>
              İptal
            </button>
            <button type="submit" className="dugme dugme-birincil">
              Transferi kaydet
            </button>
          </div>
        </form>
      </Kip>
    </div>
  )
}
