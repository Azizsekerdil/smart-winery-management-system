import { useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Alan, HataKutusu, Kip, Rozet, SayfaBasligi } from '@/components/Ortak'
import { Tablo } from '@/components/Tablo'
import { api, hataMesaji } from '@/lib/api'
import { ASAMA_ETIKET, etiket, sayi } from '@/lib/bicim'
import { useListe, useSecenekler } from '@/lib/hooks'
import { useOturum } from '@/lib/store'

interface Parti {
  id: number
  code: string
  name: string
  vintage_year: number
  wine_type: string
  stage: string
  status: string
  volume_l: number
  variety_name: string | null
  tank_code: string | null
  is_blend: boolean
  current_ph: number | null
  current_alcohol: number | null
}

interface KaynakSatiri {
  intake_id: string
  weight_kg: string
  juice_yield_l: string
}

export default function Partiler() {
  const navigate = useNavigate()
  const istemci = useQueryClient()
  const yetkiVar = useOturum((s) => s.yetkiVar)
  const [asama, setAsama] = useState('')
  const [kipAcik, setKipAcik] = useState(false)
  const [hata, setHata] = useState('')

  const liste = useListe<Parti>('/lots', asama ? { stage: asama } : {})
  const tankSecenek = useSecenekler('/tanks', 'code')
  const kabulSecenek = useSecenekler('/harvest-intakes', 'code')

  const [form, setForm] = useState({ name: '', wine_type: 'kirmizi', volume_l: '', current_tank_id: '' })
  const [kaynaklar, setKaynaklar] = useState<KaynakSatiri[]>([
    { intake_id: '', weight_kg: '', juice_yield_l: '' },
  ])

  async function partiOlustur(e: FormEvent) {
    e.preventDefault()
    setHata('')
    try {
      const gecerli = kaynaklar.filter((k) => k.intake_id && k.weight_kg)
      if (gecerli.length === 0) {
        setHata('En az bir üzüm kabul kaydı seçilmelidir.')
        return
      }
      const { data } = await api.post('/lots/with-sources', {
        name: form.name,
        wine_type: form.wine_type,
        volume_l: Number(form.volume_l || 0),
        current_tank_id: form.current_tank_id ? Number(form.current_tank_id) : undefined,
        sources: gecerli.map((k) => ({
          intake_id: Number(k.intake_id),
          weight_kg: Number(k.weight_kg),
          juice_yield_l: k.juice_yield_l ? Number(k.juice_yield_l) : undefined,
        })),
      })
      setKipAcik(false)
      setKaynaklar([{ intake_id: '', weight_kg: '', juice_yield_l: '' }])
      void istemci.invalidateQueries({ queryKey: ['/lots'] })
      navigate(`/partiler/${data.id}`)
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  return (
    <div>
      <SayfaBasligi
        baslik="Partiler"
        aciklama="Üzümden şişeye izlenebilir üretim partileri"
        eylemler={
          yetkiVar('lot:write') ? (
            <button type="button" className="dugme dugme-birincil" onClick={() => setKipAcik(true)}>
              <Plus className="h-4 w-4" /> Parti oluştur
            </button>
          ) : null
        }
      />

      <Tablo
        sutunlar={[
          { anahtar: 'code', baslik: 'Kod', genislik: '150px' },
          {
            anahtar: 'name',
            baslik: 'Parti adı',
            hucre: (r) => (
              <span className="flex items-center gap-2">
                {r.name}
                {r.is_blend && <Rozet>Kupaj</Rozet>}
              </span>
            ),
          },
          { anahtar: 'vintage_year', baslik: 'Rekolte', sagaYasli: true, genislik: '80px' },
          { anahtar: 'wine_type', baslik: 'Tip', hucre: (r) => etiket(r.wine_type) },
          { anahtar: 'variety_name', baslik: 'Çeşit', gizleKucuk: true, hucre: (r) => r.variety_name ?? '—' },
          { anahtar: 'stage', baslik: 'Aşama', hucre: (r) => <Rozet>{ASAMA_ETIKET[r.stage] ?? r.stage}</Rozet> },
          {
            anahtar: 'status',
            baslik: 'Durum',
            hucre: (r) => (
              <Rozet seviye={r.status === 'karantina' ? 'kritik' : r.status === 'aktif' ? 'dusuk' : undefined}>
                {etiket(r.status)}
              </Rozet>
            ),
          },
          { anahtar: 'volume_l', baslik: 'Hacim (L)', sagaYasli: true, hucre: (r) => sayi(r.volume_l, 0) },
          { anahtar: 'tank_code', baslik: 'Tank', hucre: (r) => r.tank_code ?? '—' },
          {
            anahtar: 'current_alcohol',
            baslik: 'Alkol',
            sagaYasli: true,
            gizleKucuk: true,
            hucre: (r) => (r.current_alcohol ? `${sayi(r.current_alcohol, 1)} %` : '—'),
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
        aramaIpucu="Parti kodu veya adı ara…"
        onSatirTikla={(r) => navigate(`/partiler/${r.id}`)}
        bosMetin="Parti kaydı yok."
        bosIpucu="Üzüm kabul kayıtlarından bir parti oluşturarak başlayın."
        ustBar={
          <select
            className="girdi w-auto"
            value={asama}
            onChange={(e) => setAsama(e.target.value)}
            aria-label="Aşamaya göre filtrele"
          >
            <option value="">Tüm aşamalar</option>
            {Object.entries(ASAMA_ETIKET).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        }
      />

      <Kip acik={kipAcik} baslik="Üzüm kabullerinden parti oluştur" onKapat={() => setKipAcik(false)} genis>
        <form onSubmit={partiOlustur} className="space-y-4">
          {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Parti adı" gerekli>
              <input
                className="girdi"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="Öküzgözü Rezerv 2026"
                minLength={2}
                required
              />
            </Alan>
            <Alan etiket="Şarap tipi">
              <select
                className="girdi"
                value={form.wine_type}
                onChange={(e) => setForm({ ...form, wine_type: e.target.value })}
              >
                <option value="kirmizi">Kırmızı</option>
                <option value="beyaz">Beyaz</option>
                <option value="rose">Roze</option>
                <option value="kopuklu">Köpüklü</option>
                <option value="tatli">Tatlı</option>
              </select>
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Başlangıç hacmi (L)" ipucu="Şıra/must hacmi">
              <input
                className="girdi"
                type="number"
                step="0.1"
                min="0"
                value={form.volume_l}
                onChange={(e) => setForm({ ...form, volume_l: e.target.value })}
              />
            </Alan>
            <Alan etiket="Tank">
              <select
                className="girdi"
                value={form.current_tank_id}
                onChange={(e) => setForm({ ...form, current_tank_id: e.target.value })}
              >
                <option value="">—</option>
                {tankSecenek.data?.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.ad} ({sayi(Number(t.ham.capacity_l), 0)} L)
                  </option>
                ))}
              </select>
            </Alan>
          </div>

          <div>
            <p className="mb-2 text-xs font-medium">Kaynak üzüm kabulleri</p>
            <div className="space-y-2">
              {kaynaklar.map((k, i) => (
                <div key={i} className="grid gap-2 sm:grid-cols-[2fr_1fr_1fr_auto]">
                  <select
                    className="girdi"
                    value={k.intake_id}
                    onChange={(e) => {
                      const y = [...kaynaklar]
                      y[i] = { ...y[i], intake_id: e.target.value }
                      setKaynaklar(y)
                    }}
                  >
                    <option value="">Kabul seçiniz…</option>
                    {kabulSecenek.data?.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.ad} · {sayi(Number(c.ham.net_weight_kg), 0)} kg
                      </option>
                    ))}
                  </select>
                  <input
                    className="girdi"
                    type="number"
                    step="0.1"
                    placeholder="kg"
                    value={k.weight_kg}
                    onChange={(e) => {
                      const y = [...kaynaklar]
                      y[i] = { ...y[i], weight_kg: e.target.value }
                      setKaynaklar(y)
                    }}
                  />
                  <input
                    className="girdi"
                    type="number"
                    step="0.1"
                    placeholder="şıra L"
                    value={k.juice_yield_l}
                    onChange={(e) => {
                      const y = [...kaynaklar]
                      y[i] = { ...y[i], juice_yield_l: e.target.value }
                      setKaynaklar(y)
                    }}
                  />
                  <button
                    type="button"
                    className="dugme dugme-ikincil"
                    onClick={() => setKaynaklar(kaynaklar.filter((_, j) => j !== i))}
                    disabled={kaynaklar.length === 1}
                    aria-label="Satırı kaldır"
                  >
                    −
                  </button>
                </div>
              ))}
            </div>
            <button
              type="button"
              className="dugme dugme-ikincil mt-2"
              onClick={() => setKaynaklar([...kaynaklar, { intake_id: '', weight_kg: '', juice_yield_l: '' }])}
            >
              <Plus className="h-3.5 w-3.5" /> Kaynak ekle
            </button>
          </div>

          <div className="flex justify-end gap-2">
            <button type="button" className="dugme dugme-ikincil" onClick={() => setKipAcik(false)}>
              İptal
            </button>
            <button type="submit" className="dugme dugme-birincil">
              Parti oluştur
            </button>
          </div>
        </form>
      </Kip>
    </div>
  )
}
