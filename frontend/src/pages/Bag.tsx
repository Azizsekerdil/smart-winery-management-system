import { useQueryClient } from '@tanstack/react-query'
import { Plus, QrCode } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { Alan, HataKutusu, Kip, Rozet, SayfaBasligi } from '@/components/Ortak'
import { Tablo } from '@/components/Tablo'
import { api, hataMesaji } from '@/lib/api'
import { etiket, para, sayi, tarih } from '@/lib/bicim'
import { useListe, useSecenekler } from '@/lib/hooks'
import { useOturum } from '@/lib/store'

type Sekme = 'kabul' | 'bag' | 'parsel' | 'cesit'

interface Kabul {
  id: number
  code: string
  harvest_date: string
  variety_name: string | null
  vineyard_name: string | null
  net_weight_kg: number
  brix: number | null
  ph: number | null
  quality_grade: string
  total_cost: number
  vintage_year: number
}

export default function Bag() {
  const [sekme, setSekme] = useState<Sekme>('kabul')
  const [kipAcik, setKipAcik] = useState(false)
  const [hata, setHata] = useState('')
  const istemci = useQueryClient()
  const yetkiVar = useOturum((s) => s.yetkiVar)

  const kabuller = useListe<Kabul>('/harvest-intakes')
  const baglar = useListe<Record<string, unknown>>('/vineyards', {}, { etkin: sekme === 'bag' })
  const parseller = useListe<Record<string, unknown>>('/parcels', {}, { etkin: sekme === 'parsel' })
  const cesitler = useListe<Record<string, unknown>>('/varieties', {}, { etkin: sekme === 'cesit' })

  const cesitSecenek = useSecenekler('/varieties')
  const bagSecenek = useSecenekler('/vineyards')
  const parselSecenek = useSecenekler('/parcels')

  const [form, setForm] = useState({
    variety_id: '',
    vineyard_id: '',
    parcel_id: '',
    harvest_date: new Date().toISOString().slice(0, 10),
    net_weight_kg: '',
    brix: '',
    ph: '',
    total_acidity: '',
    temperature_c: '',
    quality_grade: 'A',
    unit_price: '',
    vehicle_plate: '',
    notes: '',
  })

  async function kabulKaydet(e: FormEvent) {
    e.preventDefault()
    setHata('')
    try {
      const govde: Record<string, unknown> = {
        variety_id: Number(form.variety_id),
        harvest_date: form.harvest_date,
        net_weight_kg: Number(form.net_weight_kg),
        quality_grade: form.quality_grade,
      }
      if (form.vineyard_id) govde.vineyard_id = Number(form.vineyard_id)
      if (form.parcel_id) govde.parcel_id = Number(form.parcel_id)
      for (const alan of ['brix', 'ph', 'total_acidity', 'temperature_c', 'unit_price'] as const) {
        if (form[alan]) govde[alan] = Number(form[alan])
      }
      if (form.vehicle_plate) govde.vehicle_plate = form.vehicle_plate
      if (form.notes) govde.notes = form.notes

      await api.post('/harvest-intakes', govde)
      setKipAcik(false)
      void istemci.invalidateQueries({ queryKey: ['/harvest-intakes'] })
      void istemci.invalidateQueries({ queryKey: ['pano'] })
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  const sekmeler: { anahtar: Sekme; ad: string }[] = [
    { anahtar: 'kabul', ad: 'Üzüm Kabulü' },
    { anahtar: 'bag', ad: 'Bağlar' },
    { anahtar: 'parsel', ad: 'Parseller' },
    { anahtar: 'cesit', ad: 'Üzüm Çeşitleri' },
  ]

  return (
    <div>
      <SayfaBasligi
        baslik="Bağ ve Üzüm Kabulü"
        aciklama="Bağ/parsel tanımları, üzüm çeşitleri ve kantar kabul kayıtları"
        eylemler={
          sekme === 'kabul' && yetkiVar('harvest:write') ? (
            <button type="button" className="dugme dugme-birincil" onClick={() => setKipAcik(true)}>
              <Plus className="h-4 w-4" /> Üzüm kabulü
            </button>
          ) : null
        }
      />

      <div className="mb-4 flex flex-wrap gap-1 border-b" style={{ borderColor: 'var(--kenar)' }}>
        {sekmeler.map((s) => (
          <button
            key={s.anahtar}
            type="button"
            onClick={() => setSekme(s.anahtar)}
            className={`-mb-px border-b-2 px-3 py-2 text-sm transition-colors ${
              sekme === s.anahtar
                ? 'border-[var(--vurgu)] font-medium text-[var(--vurgu)]'
                : 'border-transparent hover:text-[var(--vurgu)]'
            }`}
          >
            {s.ad}
          </button>
        ))}
      </div>

      {sekme === 'kabul' && (
        <Tablo
          sutunlar={[
            { anahtar: 'code', baslik: 'Kod', genislik: '140px' },
            { anahtar: 'harvest_date', baslik: 'Hasat', hucre: (r) => tarih(r.harvest_date) },
            { anahtar: 'variety_name', baslik: 'Çeşit', hucre: (r) => r.variety_name ?? '—' },
            { anahtar: 'vineyard_name', baslik: 'Bağ', gizleKucuk: true, hucre: (r) => r.vineyard_name ?? '—' },
            { anahtar: 'net_weight_kg', baslik: 'Net kg', sagaYasli: true, hucre: (r) => sayi(r.net_weight_kg, 0) },
            { anahtar: 'brix', baslik: 'Brix', sagaYasli: true, hucre: (r) => sayi(r.brix, 1) },
            { anahtar: 'ph', baslik: 'pH', sagaYasli: true, hucre: (r) => sayi(r.ph, 2) },
            {
              anahtar: 'quality_grade',
              baslik: 'Kalite',
              hucre: (r) => (
                <Rozet seviye={r.quality_grade === 'A' ? 'dusuk' : r.quality_grade === 'red' ? 'kritik' : 'orta'}>
                  {r.quality_grade === 'red' ? 'Reddedildi' : r.quality_grade}
                </Rozet>
              ),
            },
            { anahtar: 'total_cost', baslik: 'Tutar', sagaYasli: true, gizleKucuk: true, hucre: (r) => para(r.total_cost) },
            {
              anahtar: 'qr',
              baslik: 'QR',
              genislik: '60px',
              hucre: (r) => (
                <a
                  href={`/api/v1/harvest-intakes/${r.id}/qr.png`}
                  target="_blank"
                  rel="noreferrer"
                  title="QR kodunu aç"
                  onClick={(e) => e.stopPropagation()}
                >
                  <QrCode className="h-4 w-4 opacity-70 hover:opacity-100" />
                </a>
              ),
            },
          ]}
          satirlar={kabuller.satirlar}
          yukleniyor={kabuller.isLoading}
          toplam={kabuller.toplam}
          sayfa={kabuller.sayfa}
          sayfaBoyu={kabuller.sayfaBoyu}
          onSayfa={kabuller.setSayfa}
          arama={kabuller.arama}
          onArama={kabuller.setArama}
          aramaIpucu="Kod veya plaka ara…"
          bosMetin="Üzüm kabul kaydı yok."
          bosIpucu="Bağbozumu başladığında ilk kabul kaydını girin."
        />
      )}

      {sekme === 'bag' && (
        <Tablo
          sutunlar={[
            { anahtar: 'code', baslik: 'Kod', genislik: '110px' },
            { anahtar: 'name', baslik: 'Bağ adı' },
            { anahtar: 'region', baslik: 'Bölge' },
            { anahtar: 'village', baslik: 'Köy/Mevki', gizleKucuk: true },
            { anahtar: 'altitude_m', baslik: 'Rakım (m)', sagaYasli: true, hucre: (r) => sayi(r.altitude_m as number, 0) },
            { anahtar: 'total_area_da', baslik: 'Alan (da)', sagaYasli: true, hucre: (r) => sayi(r.total_area_da as number) },
            { anahtar: 'parcel_count', baslik: 'Parsel', sagaYasli: true },
            { anahtar: 'soil_type', baslik: 'Toprak', gizleKucuk: true },
          ]}
          satirlar={baglar.satirlar}
          yukleniyor={baglar.isLoading}
          toplam={baglar.toplam}
          sayfa={baglar.sayfa}
          sayfaBoyu={baglar.sayfaBoyu}
          onSayfa={baglar.setSayfa}
          arama={baglar.arama}
          onArama={baglar.setArama}
          bosMetin="Bağ kaydı yok."
        />
      )}

      {sekme === 'parsel' && (
        <Tablo
          sutunlar={[
            { anahtar: 'code', baslik: 'Kod', genislik: '110px' },
            { anahtar: 'name', baslik: 'Parsel' },
            { anahtar: 'vineyard_name', baslik: 'Bağ' },
            { anahtar: 'variety_name', baslik: 'Çeşit' },
            { anahtar: 'area_da', baslik: 'Alan (da)', sagaYasli: true, hucre: (r) => sayi(r.area_da as number) },
            { anahtar: 'planting_year', baslik: 'Dikim', sagaYasli: true, gizleKucuk: true },
            { anahtar: 'vine_count', baslik: 'Omca', sagaYasli: true, gizleKucuk: true, hucre: (r) => sayi(r.vine_count as number, 0) },
          ]}
          satirlar={parseller.satirlar}
          yukleniyor={parseller.isLoading}
          toplam={parseller.toplam}
          sayfa={parseller.sayfa}
          sayfaBoyu={parseller.sayfaBoyu}
          onSayfa={parseller.setSayfa}
          arama={parseller.arama}
          onArama={parseller.setArama}
          bosMetin="Parsel kaydı yok."
        />
      )}

      {sekme === 'cesit' && (
        <Tablo
          sutunlar={[
            { anahtar: 'code', baslik: 'Kod', genislik: '110px' },
            { anahtar: 'name', baslik: 'Çeşit' },
            { anahtar: 'color', baslik: 'Renk', hucre: (r) => etiket(r.color as string) },
            { anahtar: 'origin', baslik: 'Menşe' },
            {
              anahtar: 'brix',
              baslik: 'Hedef Brix',
              hucre: (r) =>
                r.target_brix_min ? `${sayi(r.target_brix_min as number, 1)}–${sayi(r.target_brix_max as number, 1)}` : '—',
            },
            {
              anahtar: 'ph',
              baslik: 'Hedef pH',
              gizleKucuk: true,
              hucre: (r) =>
                r.target_ph_min ? `${sayi(r.target_ph_min as number, 2)}–${sayi(r.target_ph_max as number, 2)}` : '—',
            },
          ]}
          satirlar={cesitler.satirlar}
          yukleniyor={cesitler.isLoading}
          toplam={cesitler.toplam}
          sayfa={cesitler.sayfa}
          sayfaBoyu={cesitler.sayfaBoyu}
          onSayfa={cesitler.setSayfa}
          arama={cesitler.arama}
          onArama={cesitler.setArama}
          bosMetin="Üzüm çeşidi tanımlı değil."
        />
      )}

      {/* ------------------------------------------------------- kabul formu */}
      <Kip acik={kipAcik} baslik="Yeni üzüm kabulü" onKapat={() => setKipAcik(false)} genis>
        <form onSubmit={kabulKaydet} className="space-y-4">
          {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

          <div className="grid gap-3 sm:grid-cols-3">
            <Alan etiket="Üzüm çeşidi" gerekli>
              <select
                className="girdi"
                value={form.variety_id}
                onChange={(e) => setForm({ ...form, variety_id: e.target.value })}
                required
              >
                <option value="">Seçiniz…</option>
                {cesitSecenek.data?.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.ad}
                  </option>
                ))}
              </select>
            </Alan>
            <Alan etiket="Bağ">
              <select
                className="girdi"
                value={form.vineyard_id}
                onChange={(e) => setForm({ ...form, vineyard_id: e.target.value })}
              >
                <option value="">—</option>
                {bagSecenek.data?.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.ad}
                  </option>
                ))}
              </select>
            </Alan>
            <Alan etiket="Parsel">
              <select
                className="girdi"
                value={form.parcel_id}
                onChange={(e) => setForm({ ...form, parcel_id: e.target.value })}
              >
                <option value="">—</option>
                {parselSecenek.data?.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.ad}
                  </option>
                ))}
              </select>
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <Alan etiket="Hasat tarihi" gerekli>
              <input
                className="girdi"
                type="date"
                value={form.harvest_date}
                onChange={(e) => setForm({ ...form, harvest_date: e.target.value })}
                required
              />
            </Alan>
            <Alan etiket="Net ağırlık (kg)" gerekli>
              <input
                className="girdi"
                type="number"
                step="0.01"
                min="0.01"
                value={form.net_weight_kg}
                onChange={(e) => setForm({ ...form, net_weight_kg: e.target.value })}
                required
              />
            </Alan>
            <Alan etiket="Araç plakası">
              <input
                className="girdi"
                value={form.vehicle_plate}
                onChange={(e) => setForm({ ...form, vehicle_plate: e.target.value })}
                placeholder="35 ABC 123"
              />
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-4">
            <Alan etiket="Brix (°Bx)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={form.brix}
                onChange={(e) => setForm({ ...form, brix: e.target.value })}
              />
            </Alan>
            <Alan etiket="pH">
              <input
                className="girdi"
                type="number"
                step="0.01"
                value={form.ph}
                onChange={(e) => setForm({ ...form, ph: e.target.value })}
              />
            </Alan>
            <Alan etiket="Toplam asitlik (g/L)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={form.total_acidity}
                onChange={(e) => setForm({ ...form, total_acidity: e.target.value })}
              />
            </Alan>
            <Alan etiket="Sıcaklık (°C)">
              <input
                className="girdi"
                type="number"
                step="0.1"
                value={form.temperature_c}
                onChange={(e) => setForm({ ...form, temperature_c: e.target.value })}
              />
            </Alan>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <Alan etiket="Kalite sınıfı">
              <select
                className="girdi"
                value={form.quality_grade}
                onChange={(e) => setForm({ ...form, quality_grade: e.target.value })}
              >
                <option value="A">A — Birinci sınıf</option>
                <option value="B">B — İkinci sınıf</option>
                <option value="C">C — Üçüncü sınıf</option>
                <option value="red">Reddedildi</option>
              </select>
            </Alan>
            <Alan etiket="Birim fiyat (TRY/kg)">
              <input
                className="girdi"
                type="number"
                step="0.01"
                min="0"
                value={form.unit_price}
                onChange={(e) => setForm({ ...form, unit_price: e.target.value })}
              />
            </Alan>
          </div>

          <Alan etiket="Notlar">
            <textarea
              className="girdi"
              rows={2}
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
            />
          </Alan>

          <div className="flex justify-end gap-2">
            <button type="button" className="dugme dugme-ikincil" onClick={() => setKipAcik(false)}>
              İptal
            </button>
            <button type="submit" className="dugme dugme-birincil">
              Kaydet
            </button>
          </div>
        </form>
      </Kip>
    </div>
  )
}
