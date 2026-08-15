import { useQuery } from '@tanstack/react-query'
import { Download, FileSpreadsheet, FileText, Table2 } from 'lucide-react'
import { useState } from 'react'
import { Grafik } from '@/components/Grafik'
import { Bos, HataKutusu, Kart, SayfaBasligi, Yukleniyor } from '@/components/Ortak'
import { api, dosyaIndir, hataMesaji } from '@/lib/api'
import { para, sayi, yuzde } from '@/lib/bicim'
import { useOturum } from '@/lib/store'

const RAPORLAR = [
  { kod: 'uretim', ad: 'Üzüm kabul / üretim', aciklama: 'Kantar kayıtları, kalite ve tutarlar' },
  { kod: 'maliyet', ad: 'Parti bazlı maliyet', aciklama: 'Üzüm, katkı, ambalaj ve dolaylı giderler' },
  { kod: 'stok', ad: 'Stok durumu', aciklama: 'Mevcut miktar, minimum stok, değer' },
  { kod: 'laboratuvar', ad: 'Laboratuvar analizleri', aciklama: 'Tüm parametreler ve onay durumu' },
  { kod: 'fermantasyon', ad: 'Fermantasyon', aciklama: 'Başlangıç/bitiş, maya, ölçüm sayısı' },
]

export default function Raporlar() {
  const yetkiVar = useOturum((s) => s.yetkiVar)
  const [hata, setHata] = useState('')
  const [indiriliyor, setIndiriliyor] = useState('')

  const uretim = useQuery({
    queryKey: ['/reports/production'],
    queryFn: async () => (await api.get('/reports/production')).data,
  })

  const maliyet = useQuery({
    queryKey: ['/reports/cost/summary'],
    queryFn: async () => (await api.get('/reports/cost/summary', { params: { limit: 40 } })).data as Record<string, unknown>[],
    enabled: yetkiVar('cost:read'),
    retry: false,
  })

  async function indir(rapor: string, fmt: string) {
    setHata('')
    setIndiriliyor(`${rapor}-${fmt}`)
    try {
      await dosyaIndir('/reports/export', { report: rapor, fmt })
    } catch (err) {
      setHata(hataMesaji(err))
    } finally {
      setIndiriliyor('')
    }
  }

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Raporlar"
        aciklama="Üretim performansı, maliyet analizi ve dışa aktarma"
      />

      {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

      {/* ------------------------------------------------------ üretim özeti */}
      {uretim.isLoading ? (
        <Yukleniyor />
      ) : uretim.data ? (
        <>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
            {[
              ['Üzüm kabulü', `${sayi(uretim.data.intake_kg, 0)} kg`],
              ['Kabul sayısı', sayi(uretim.data.intake_count, 0)],
              ['Şişelenen', `${sayi(uretim.data.bottles_produced, 0)} şişe`],
              ['Aktif parti', sayi(uretim.data.active_lots, 0)],
              [
                'Verim',
                uretim.data.yield_l_per_kg ? `${sayi(uretim.data.yield_l_per_kg, 3)} L/kg` : '—',
              ],
            ].map(([ad, deger]) => (
              <div key={ad} className="kart p-4">
                <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
                  {ad}
                </p>
                <p className="mt-1 text-xl font-semibold">{deger}</p>
              </div>
            ))}
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            <Kart baslik="Çeşit bazlı üzüm kabulü">
              <Grafik
                veriVar={uretim.data.by_variety.length > 0}
                secenek={{
                  tooltip: { trigger: 'item', valueFormatter: (v) => `${sayi(v, 0)} kg` },
                  legend: { orient: 'vertical', right: 0, top: 'center', type: 'scroll' },
                  series: [
                    {
                      type: 'pie',
                      radius: ['45%', '72%'],
                      center: ['36%', '52%'],
                      label: { show: false },
                      itemStyle: { borderRadius: 6, borderWidth: 2 },
                      data: uretim.data.by_variety.map((v: { label: string; value: number }) => ({
                        name: v.label,
                        value: v.value,
                      })),
                    },
                  ],
                }}
              />
            </Kart>

            <Kart baslik="Aylık üzüm kabulü">
              <Grafik
                veriVar={uretim.data.by_month.length > 0}
                secenek={{
                  tooltip: { trigger: 'axis', valueFormatter: (v) => `${sayi(v, 0)} kg` },
                  xAxis: {
                    type: 'category',
                    data: uretim.data.by_month.map((m: { label: string }) => m.label),
                  },
                  yAxis: { type: 'value' },
                  series: [
                    {
                      type: 'bar',
                      data: uretim.data.by_month.map((m: { value: number }) => m.value),
                      itemStyle: { borderRadius: [4, 4, 0, 0] },
                    },
                  ],
                }}
              />
            </Kart>
          </div>
        </>
      ) : null}

      {/* ---------------------------------------------------- maliyet tablosu */}
      {yetkiVar('cost:read') && (
        <Kart baslik="Parti bazlı maliyet özeti" govdeSinif="p-0">
          {maliyet.isLoading ? (
            <Yukleniyor />
          ) : (maliyet.data?.length ?? 0) === 0 ? (
            <Bos metin="Maliyet hesaplanacak parti yok." />
          ) : (
            <div className="overflow-x-auto">
              <table className="tablo">
                <thead>
                  <tr>
                    <th>Parti</th>
                    <th>Ad</th>
                    <th className="text-right">Rekolte</th>
                    <th className="text-right">Hacim (L)</th>
                    <th className="text-right">Toplam maliyet</th>
                    <th className="text-right">TRY/L</th>
                    <th className="text-right">TRY/şişe</th>
                    <th className="text-right">Şişe</th>
                    <th className="text-right">Fire</th>
                  </tr>
                </thead>
                <tbody>
                  {maliyet.data?.map((m) => (
                    <tr key={String(m.lot_id)}>
                      <td className="font-mono text-xs">{String(m.lot_code)}</td>
                      <td>{String(m.lot_name)}</td>
                      <td className="text-right">{String(m.vintage_year)}</td>
                      <td className="text-right tabular-nums">{sayi(m.volume_l as number, 0)}</td>
                      <td className="text-right tabular-nums font-medium">{para(m.total_cost as number)}</td>
                      <td className="text-right tabular-nums">{para(m.cost_per_liter as number)}</td>
                      <td className="text-right tabular-nums">
                        {m.cost_per_bottle ? para(m.cost_per_bottle as number) : '—'}
                      </td>
                      <td className="text-right tabular-nums">{sayi(m.bottles_produced as number, 0)}</td>
                      <td className="text-right tabular-nums">{yuzde(m.loss_percent as number)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Kart>
      )}

      {/* ------------------------------------------------------- dışa aktarma */}
      <Kart
        baslik="Dışa aktarma"
        aciklama="Excel, CSV ve PDF biçimlerinde indirin · her indirme denetim günlüğüne yazılır"
      >
        {!yetkiVar('report:export') ? (
          <Bos metin="Dışa aktarma yetkiniz yok." />
        ) : (
          <div className="space-y-2">
            {RAPORLAR.map((r) => (
              <div
                key={r.kod}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border p-3"
                style={{ borderColor: 'var(--kenar)' }}
              >
                <div>
                  <p className="text-sm font-medium">{r.ad}</p>
                  <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
                    {r.aciklama}
                  </p>
                </div>
                <div className="flex gap-2">
                  {(
                    [
                      ['xlsx', 'Excel', <FileSpreadsheet key="x" className="h-3.5 w-3.5" />],
                      ['csv', 'CSV', <Table2 key="c" className="h-3.5 w-3.5" />],
                      ['pdf', 'PDF', <FileText key="p" className="h-3.5 w-3.5" />],
                    ] as const
                  ).map(([fmt, ad, simge]) => (
                    <button
                      key={fmt}
                      type="button"
                      className="dugme dugme-ikincil text-xs"
                      onClick={() => indir(r.kod, fmt)}
                      disabled={indiriliyor === `${r.kod}-${fmt}`}
                    >
                      {indiriliyor === `${r.kod}-${fmt}` ? (
                        <Download className="h-3.5 w-3.5 animate-bounce" />
                      ) : (
                        simge
                      )}
                      {ad}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </Kart>
    </div>
  )
}
