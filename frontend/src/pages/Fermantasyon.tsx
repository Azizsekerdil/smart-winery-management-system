import { useQuery, useQueryClient } from '@tanstack/react-query'
import { AlertTriangle, LineChart, Plus, Sparkles, Thermometer } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { Grafik } from '@/components/Grafik'
import {
  Alan,
  Bos,
  HataKutusu,
  Ilerleme,
  Kart,
  Kip,
  Rozet,
  SayfaBasligi,
  Yukleniyor,
} from '@/components/Ortak'
import { Tablo } from '@/components/Tablo'
import { api, hataMesaji } from '@/lib/api'
import { etiket, sayi, tarih, tarihSaat, yuzde } from '@/lib/bicim'
import { useListe, useSecenekler } from '@/lib/hooks'
import { useOturum } from '@/lib/store'

interface Ferm {
  id: number
  code: string
  lot_code: string | null
  tank_code: string | null
  ferm_type: string
  status: string
  start_date: string
  predicted_end_date: string | null
  initial_brix: number | null
  target_brix: number
  last_brix: number | null
  last_temperature_c: number | null
  last_reading_at: string | null
  temp_min_c: number
  temp_max_c: number
  progress_percent: number
  reading_count: number
  active_alerts: number
  volume_l: number
  yeast_strain: string | null
}

export default function Fermantasyon() {
  const istemci = useQueryClient()
  const yetkiVar = useOturum((s) => s.yetkiVar)
  const [durum, setDurum] = useState('devam_ediyor')
  const [secili, setSecili] = useState<Ferm | null>(null)
  const [olcumAcik, setOlcumAcik] = useState(false)
  const [baslatAcik, setBaslatAcik] = useState(false)
  const [hata, setHata] = useState('')

  const liste = useListe<Ferm>('/fermentations', durum ? { status: durum } : {})
  const partiSecenek = useSecenekler('/lots', 'code')
  const tankSecenek = useSecenekler('/tanks', 'code')

  const egri = useQuery({
    queryKey: ['/fermentations', secili?.id, 'curve'],
    queryFn: async () => (await api.get(`/fermentations/${secili!.id}/curve`)).data,
    enabled: !!secili,
  })

  const [olcum, setOlcum] = useState({
    temperature_c: '',
    brix: '',
    density: '',
    ph: '',
    volatile_acidity: '',
    free_so2: '',
    cap_management: '',
    notes: '',
  })

  const [baslat, setBaslat] = useState({
    lot_id: '',
    tank_id: '',
    initial_brix: '',
    target_brix: '-1',
    temp_min_c: '24',
    temp_max_c: '29',
    yeast_strain: '',
    volume_l: '',
  })

  async function olcumKaydet(e: FormEvent) {
    e.preventDefault()
    if (!secili) return
    setHata('')
    try {
      const govde: Record<string, unknown> = {}
      for (const [k, v] of Object.entries(olcum)) {
        if (!v) continue
        govde[k] = ['cap_management', 'notes'].includes(k) ? v : Number(v)
      }
      await api.post(`/fermentations/${secili.id}/readings`, govde)
      setOlcumAcik(false)
      setOlcum({
        temperature_c: '',
        brix: '',
        density: '',
        ph: '',
        volatile_acidity: '',
        free_so2: '',
        cap_management: '',
        notes: '',
      })
      void istemci.invalidateQueries({ queryKey: ['/fermentations'] })
      void istemci.invalidateQueries({ queryKey: ['pano'] })
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  async function fermBaslat(e: FormEvent) {
    e.preventDefault()
    setHata('')
    try {
      await api.post('/fermentations/start', {
        lot_id: Number(baslat.lot_id),
        tank_id: baslat.tank_id ? Number(baslat.tank_id) : undefined,
        initial_brix: baslat.initial_brix ? Number(baslat.initial_brix) : undefined,
        target_brix: Number(baslat.target_brix),
        temp_min_c: Number(baslat.temp_min_c),
        temp_max_c: Number(baslat.temp_max_c),
        yeast_strain: baslat.yeast_strain || undefined,
        volume_l: baslat.volume_l ? Number(baslat.volume_l) : 0,
      })
      setBaslatAcik(false)
      void istemci.invalidateQueries({ queryKey: ['/fermentations'] })
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Fermantasyon"
        aciklama="Günlük ölçümler, eğriler, eşik alarmları ve tahmini bitiş"
        eylemler={
          yetkiVar('fermentation:write') ? (
            <button type="button" className="dugme dugme-birincil" onClick={() => setBaslatAcik(true)}>
              <Plus className="h-4 w-4" /> Fermantasyon başlat
            </button>
          ) : null
        }
      />

      <Tablo
        sutunlar={[
          { anahtar: 'code', baslik: 'Kod', genislik: '140px' },
          { anahtar: 'lot_code', baslik: 'Parti', hucre: (r) => r.lot_code ?? '—' },
          { anahtar: 'tank_code', baslik: 'Tank', hucre: (r) => r.tank_code ?? '—' },
          { anahtar: 'ferm_type', baslik: 'Tür', gizleKucuk: true, hucre: (r) => etiket(r.ferm_type) },
          { anahtar: 'status', baslik: 'Durum', hucre: (r) => <Rozet>{etiket(r.status)}</Rozet> },
          { anahtar: 'start_date', baslik: 'Başlangıç', gizleKucuk: true, hucre: (r) => tarih(r.start_date) },
          {
            anahtar: 'last_brix',
            baslik: 'Brix',
            sagaYasli: true,
            hucre: (r) => (
              <span>
                {sayi(r.last_brix, 1)}
                <span className="text-xs" style={{ color: 'var(--metin-2)' }}>
                  {' '}
                  / {sayi(r.target_brix, 1)}
                </span>
              </span>
            ),
          },
          {
            anahtar: 'last_temperature_c',
            baslik: 'Sıcaklık',
            sagaYasli: true,
            hucre: (r) => {
              if (r.last_temperature_c === null) return '—'
              const disi = r.last_temperature_c > r.temp_max_c || r.last_temperature_c < r.temp_min_c
              return (
                <span className={disi ? 'font-semibold text-amber-600 dark:text-amber-400' : ''}>
                  {disi && <AlertTriangle className="mr-1 inline h-3 w-3" />}
                  {sayi(r.last_temperature_c, 1)} °C
                </span>
              )
            },
          },
          {
            anahtar: 'progress_percent',
            baslik: 'İlerleme',
            genislik: '150px',
            hucre: (r) => (
              <div className="flex items-center gap-2">
                <Ilerleme deger={r.progress_percent} />
                <span className="w-10 text-right text-xs tabular-nums">{yuzde(r.progress_percent, 0)}</span>
              </div>
            ),
          },
          {
            anahtar: 'active_alerts',
            baslik: 'Anomali',
            sagaYasli: true,
            gizleKucuk: true,
            hucre: (r) => (r.active_alerts > 0 ? <Rozet seviye="uyari">{r.active_alerts}</Rozet> : '—'),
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
        onSatirTikla={(r) => setSecili(r)}
        bosMetin="Fermantasyon kaydı yok."
        ustBar={
          <select
            className="girdi w-auto"
            value={durum}
            onChange={(e) => setDurum(e.target.value)}
            aria-label="Duruma göre filtrele"
          >
            <option value="">Tüm durumlar</option>
            <option value="devam_ediyor">Devam ediyor</option>
            <option value="tamamlandi">Tamamlandı</option>
            <option value="planlandi">Planlandı</option>
            <option value="durakladi">Duraklandı</option>
          </select>
        }
      />

      {secili && (
        <Kart
          baslik={
            <span className="flex items-center gap-1.5">
              <LineChart className="h-4 w-4" /> {secili.code} — fermantasyon eğrisi
            </span>
          }
          aciklama={`${secili.lot_code ?? ''} · maya: ${secili.yeast_strain ?? '—'} · ${sayi(secili.volume_l, 0)} L`}
          sag={
            yetkiVar('fermentation:write') && secili.status === 'devam_ediyor' ? (
              <button type="button" className="dugme dugme-birincil" onClick={() => setOlcumAcik(true)}>
                <Thermometer className="h-4 w-4" /> Ölçüm gir
              </button>
            ) : null
          }
        >
          {egri.isLoading ? (
            <Yukleniyor />
          ) : !egri.data || egri.data.labels.length === 0 ? (
            <Bos metin="Henüz ölçüm girilmemiş." ipucu="İlk ölçümü girerek eğriyi başlatın." />
          ) : (
            <>
              <Grafik
                yukseklik={340}
                secenek={{
                  tooltip: { trigger: 'axis' },
                  legend: { data: ['Brix', 'Sıcaklık (°C)', 'pH'] },
                  xAxis: {
                    type: 'category',
                    data: egri.data.labels.map((d: string) =>
                      new Date(d).toLocaleDateString('tr-TR', { day: '2-digit', month: 'short' }),
                    ),
                  },
                  yAxis: [
                    { type: 'value', name: 'Brix', position: 'left' },
                    { type: 'value', name: '°C', position: 'right', splitLine: { show: false } },
                  ],
                  series: [
                    {
                      name: 'Brix',
                      type: 'line',
                      smooth: true,
                      data: egri.data.brix,
                      markLine: {
                        silent: true,
                        symbol: 'none',
                        label: { formatter: 'Hedef Brix' },
                        data: [{ yAxis: egri.data.target_brix }],
                      },
                    },
                    {
                      name: 'Sıcaklık (°C)',
                      type: 'line',
                      yAxisIndex: 1,
                      smooth: true,
                      data: egri.data.temperature,
                      markArea: {
                        silent: true,
                        itemStyle: { color: 'rgba(46,139,111,0.10)' },
                        data: [[{ yAxis: egri.data.temp_min_c }, { yAxis: egri.data.temp_max_c }]],
                      },
                    },
                    { name: 'pH', type: 'line', smooth: true, data: egri.data.ph, yAxisIndex: 1 },
                  ],
                }}
              />
              {egri.data.predicted_end_date ? (
                <div className="mt-3 flex items-start gap-2 rounded-lg border p-3" style={{ borderColor: 'var(--kenar)' }}>
                  <Sparkles className="mt-0.5 h-4 w-4 shrink-0" style={{ color: 'var(--vurgu)' }} />
                  <div>
                    <p className="text-sm font-medium">
                      Tahmini bitiş: {tarihSaat(egri.data.predicted_end_date)}
                    </p>
                    <p className="mt-0.5 text-xs" style={{ color: 'var(--metin-2)' }}>
                      {egri.data.prediction_note} — Bu tahmin son ölçümlerin doğrusal eğiminden
                      hesaplanır ve karar destek amaçlıdır.
                    </p>
                  </div>
                </div>
              ) : egri.data.prediction_note ? (
                <div className="mt-3 rounded-lg border border-amber-500/40 bg-amber-500/10 p-3 text-xs text-amber-700 dark:text-amber-300">
                  {egri.data.prediction_note}
                </div>
              ) : null}
              {egri.data.anomalies?.length > 0 && (
                <p className="mt-2 text-xs text-amber-600 dark:text-amber-400">
                  {egri.data.anomalies.length} ölçümde anomali işaretlendi.
                </p>
              )}
            </>
          )}
        </Kart>
      )}

      {/* --------------------------------------------------------- ölçüm formu */}
      <Kip acik={olcumAcik} baslik={`Ölçüm gir — ${secili?.code ?? ''}`} onKapat={() => setOlcumAcik(false)}>
        <form onSubmit={olcumKaydet} className="space-y-4">
          {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}
          <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
            En az bir ölçüm değeri girilmelidir. Hedef sıcaklık aralığı:{' '}
            {sayi(secili?.temp_min_c, 1)}–{sayi(secili?.temp_max_c, 1)} °C
          </p>

          <div className="grid gap-3 sm:grid-cols-3">
            <Alan etiket="Sıcaklık (°C)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={olcum.temperature_c}
                onChange={(e) => setOlcum({ ...olcum, temperature_c: e.target.value })}
              />
            </Alan>
            <Alan etiket="Brix (°Bx)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={olcum.brix}
                onChange={(e) => setOlcum({ ...olcum, brix: e.target.value })}
              />
            </Alan>
            <Alan etiket="Yoğunluk">
              <input
                className="girdi"
                type="number"
                step="0.0001"
                value={olcum.density}
                onChange={(e) => setOlcum({ ...olcum, density: e.target.value })}
              />
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <Alan etiket="pH">
              <input
                className="girdi"
                type="number"
                step="0.01"
                value={olcum.ph}
                onChange={(e) => setOlcum({ ...olcum, ph: e.target.value })}
              />
            </Alan>
            <Alan etiket="Uçucu asitlik (g/L)">
              <input
                className="girdi"
                type="number"
                step="0.01"
                value={olcum.volatile_acidity}
                onChange={(e) => setOlcum({ ...olcum, volatile_acidity: e.target.value })}
              />
            </Alan>
            <Alan etiket="Serbest SO₂ (mg/L)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={olcum.free_so2}
                onChange={(e) => setOlcum({ ...olcum, free_so2: e.target.value })}
              />
            </Alan>
          </div>

          <Alan etiket="Şapka yönetimi">
            <input
              className="girdi"
              value={olcum.cap_management}
              onChange={(e) => setOlcum({ ...olcum, cap_management: e.target.value })}
              placeholder="Pigeage / Remontage / Délestage"
            />
          </Alan>

          <Alan etiket="Not">
            <textarea
              className="girdi"
              rows={2}
              value={olcum.notes}
              onChange={(e) => setOlcum({ ...olcum, notes: e.target.value })}
            />
          </Alan>

          <div className="flex justify-end gap-2">
            <button type="button" className="dugme dugme-ikincil" onClick={() => setOlcumAcik(false)}>
              İptal
            </button>
            <button type="submit" className="dugme dugme-birincil">
              Ölçümü kaydet
            </button>
          </div>
        </form>
      </Kip>

      {/* ---------------------------------------------------- fermantasyon başlat */}
      <Kip acik={baslatAcik} baslik="Fermantasyon başlat" onKapat={() => setBaslatAcik(false)}>
        <form onSubmit={fermBaslat} className="space-y-4">
          {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

          <Alan etiket="Parti" gerekli>
            <select
              className="girdi"
              value={baslat.lot_id}
              onChange={(e) => setBaslat({ ...baslat, lot_id: e.target.value })}
              required
            >
              <option value="">Seçiniz…</option>
              {partiSecenek.data?.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.ad} — {String(p.ham.name)}
                </option>
              ))}
            </select>
          </Alan>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Tank">
              <select
                className="girdi"
                value={baslat.tank_id}
                onChange={(e) => setBaslat({ ...baslat, tank_id: e.target.value })}
              >
                <option value="">—</option>
                {tankSecenek.data?.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.ad}
                  </option>
                ))}
              </select>
            </Alan>
            <Alan etiket="Hacim (L)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={baslat.volume_l}
                onChange={(e) => setBaslat({ ...baslat, volume_l: e.target.value })}
              />
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Başlangıç Brix">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={baslat.initial_brix}
                onChange={(e) => setBaslat({ ...baslat, initial_brix: e.target.value })}
              />
            </Alan>
            <Alan etiket="Hedef Brix" ipucu="Kuru şaraplarda genellikle -1 ile 0 arası">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={baslat.target_brix}
                onChange={(e) => setBaslat({ ...baslat, target_brix: e.target.value })}
              />
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Min. sıcaklık (°C)">
              <input
                className="girdi"
                type="number"
                step="0.5"
                value={baslat.temp_min_c}
                onChange={(e) => setBaslat({ ...baslat, temp_min_c: e.target.value })}
              />
            </Alan>
            <Alan etiket="Maks. sıcaklık (°C)">
              <input
                className="girdi"
                type="number"
                step="0.5"
                value={baslat.temp_max_c}
                onChange={(e) => setBaslat({ ...baslat, temp_max_c: e.target.value })}
              />
            </Alan>
          </div>

          <Alan etiket="Maya suşu">
            <input
              className="girdi"
              value={baslat.yeast_strain}
              onChange={(e) => setBaslat({ ...baslat, yeast_strain: e.target.value })}
              placeholder="Saccharomyces cerevisiae EC-1118"
            />
          </Alan>

          <div className="flex justify-end gap-2">
            <button type="button" className="dugme dugme-ikincil" onClick={() => setBaslatAcik(false)}>
              İptal
            </button>
            <button type="submit" className="dugme dugme-birincil">
              Başlat
            </button>
          </div>
        </form>
      </Kip>
    </div>
  )
}
