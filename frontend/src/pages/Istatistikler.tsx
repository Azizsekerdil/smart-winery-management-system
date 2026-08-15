import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Grafik } from '@/components/Grafik'
import { Bos, Kart, Rozet, SayfaBasligi, Yukleniyor } from '@/components/Ortak'
import { api } from '@/lib/api'
import { sayi, yuzde } from '@/lib/bicim'
import { useOturum } from '@/lib/store'

/**
 * İstatistikler — "işletme nasıl gidiyor?" sorusunu yanıtlar.
 *
 * Kontrol Paneli anlık durumu gösterir; burası verimlilik, kayıp, kalite
 * tutarlılığı ve dönem karşılaştırması sunar.
 *
 * Her sekme KENDİ yetkisiyle korunur ve yetkisiz sekme hiç istenmez: tek bir
 * uç nokta kullanılsaydı `report:read` taşıyan ama `cost:read`/`lab:read`
 * taşımayan roller (satış, depo) maliyet ve laboratuvar verisini görürdü.
 */

interface Sekme {
  kod: string
  ad: string
  yetki: string
}

const SEKMELER: Sekme[] = [
  { kod: 'hasat', ad: 'Bağ ve Hasat', yetki: 'harvest:read' },
  { kod: 'fire', ad: 'Kayıp Zinciri', yetki: 'lot:read' },
  { kod: 'fermantasyon', ad: 'Fermantasyon', yetki: 'fermentation:read' },
  { kod: 'laboratuvar', ad: 'Laboratuvar', yetki: 'lab:read' },
  { kod: 'siseleme', ad: 'Şişeleme', yetki: 'bottling:read' },
  { kod: 'fici', ad: 'Fıçı', yetki: 'barrel:read' },
  { kod: 'stok', ad: 'Stok', yetki: 'inventory:read' },
  { kod: 'bakim', ad: 'Bakım', yetki: 'maintenance:read' },
]

const RENK = ['#b52a57', '#8c5b2f', '#5f7a4a', '#4a6d8c', '#7a4a7a', '#8c7a2f']

/** API yanıtı `unknown` gelir; grafik verisi kesin tiplere indirgenir. */
type Kayit = Record<string, unknown>

const n = (v: unknown): number => Number(v ?? 0)
const metin = (v: unknown): string => (v === null || v === undefined ? '—' : String(v))
const list = (v: unknown): Kayit[] => (Array.isArray(v) ? (v as Kayit[]) : [])
const obj = (v: unknown): Kayit => (v && typeof v === 'object' ? (v as Kayit) : {})

/** Sayı ya da yoksa null — '0' ile 'veri yok' ayrımı korunur. */
const nOrNull = (v: unknown): number | null =>
  v === null || v === undefined ? null : Number(v)

/** Değer yoksa '—' gösterir; '0' ile 'veri yok' karıştırılmamalı. */
function deger(v: number | null | undefined, bicim: (n: number) => string): string {
  return v === null || v === undefined ? '—' : bicim(v)
}

function Gosterge({ etiket, deger: d, ipucu }: { etiket: string; deger: string; ipucu?: string }) {
  return (
    <div className="kart p-4">
      <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
        {etiket}
      </p>
      <p className="mt-1 text-xl font-semibold">{d}</p>
      {ipucu && (
        <p className="mt-0.5 text-[11px]" style={{ color: 'var(--metin-2)' }}>
          {ipucu}
        </p>
      )}
    </div>
  )
}

export default function Istatistikler() {
  const yetkiVar = useOturum((s) => s.yetkiVar)
  const gorunur = SEKMELER.filter((s) => yetkiVar(s.yetki))
  const [aktif, setAktif] = useState(gorunur[0]?.kod ?? '')
  const [yil, setYil] = useState<string>('')

  const yilliKonu = ['hasat', 'fire', 'fermantasyon', 'siseleme'].includes(aktif)

  const sorgu = useQuery({
    queryKey: ['/statistics', aktif, yilliKonu ? yil : ''],
    queryFn: async () =>
      (
        await api.get(`/statistics/${aktif}`, {
          params: yilliKonu && yil ? { yil: Number(yil) } : undefined,
        })
      ).data as Kayit,
    enabled: !!aktif,
    retry: false,
  })

  if (gorunur.length === 0) {
    return (
      <div className="space-y-5">
        <SayfaBasligi baslik="İstatistikler" />
        <Bos metin="Görüntüleyebileceğiniz istatistik bulunmuyor." />
      </div>
    )
  }

  const v = sorgu.data as Kayit | undefined

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="İstatistikler"
        aciklama="Verimlilik, kayıp ve kalite tutarlılığı · dönem karşılaştırmalı"
        eylemler={
          yilliKonu ? (
            <select
              className="girdi w-auto"
              value={yil}
              onChange={(e) => setYil(e.target.value)}
              aria-label="Rekolte yılı"
            >
              <option value="">Tüm yıllar</option>
              {Array.from({ length: 6 }, (_, i) => new Date().getFullYear() - i).map((y) => (
                <option key={y} value={y}>
                  {y}
                </option>
              ))}
            </select>
          ) : undefined
        }
      />

      {/* ------------------------------------------------------------ sekmeler */}
      <div className="flex flex-wrap gap-1.5" role="tablist">
        {gorunur.map((s) => (
          <button
            key={s.kod}
            type="button"
            role="tab"
            aria-selected={aktif === s.kod}
            onClick={() => setAktif(s.kod)}
            className={
              aktif === s.kod ? 'dugme dugme-birincil' : 'dugme dugme-ikincil'
            }
          >
            {metin(s.ad)}
          </button>
        ))}
      </div>

      {sorgu.isLoading && <Yukleniyor metin="İstatistikler hesaplanıyor…" />}

      {v && aktif === 'hasat' && <HasatGorunumu v={v} />}
      {v && aktif === 'fire' && <FireGorunumu v={v} />}
      {v && aktif === 'fermantasyon' && <FermantasyonGorunumu v={v} />}
      {v && aktif === 'laboratuvar' && <LaboratuvarGorunumu v={v} />}
      {v && aktif === 'siseleme' && <SiselemeGorunumu v={v} />}
      {v && aktif === 'fici' && <FiciGorunumu v={v} />}
      {v && aktif === 'stok' && <StokGorunumu v={v} />}
      {v && aktif === 'bakim' && <BakimGorunumu v={v} />}
    </div>
  )
}

/* ------------------------------------------------------------------- hasat */
function HasatGorunumu({ v }: { v: Kayit }) {
  const parseller = list(v.parseller)
  const cesitler = list(v.cesitler)
  const yillar = list(v.yillar)
  const kalite = list(v.kalite_dagilimi)

  return (
    <div className="space-y-5">
      <div className="grid gap-5 lg:grid-cols-2">
        <Kart baslik="Rekolte yılı karşılaştırması" aciklama="Toplam üzüm ve ortalama Brix">
          {yillar.length ? (
            <Grafik
              yukseklik={280}
              secenek={{
                tooltip: { trigger: 'axis' },
                legend: { data: ['Üzüm (kg)', 'Ort. Brix'] },
                xAxis: { type: 'category', data: yillar.map((y) => String(y.yil)) },
                yAxis: [
                  { type: 'value', name: 'kg' },
                  { type: 'value', name: 'Brix' },
                ],
                series: [
                  {
                    name: 'Üzüm (kg)',
                    type: 'bar',
                    data: yillar.map((y) => n(y.kg)),
                    itemStyle: { color: RENK[0] },
                  },
                  {
                    name: 'Ort. Brix',
                    type: 'line',
                    yAxisIndex: 1,
                    data: yillar.map((y) => n(y.ort_brix)),
                    itemStyle: { color: RENK[2] },
                  },
                ],
              }}
            />
          ) : (
            <Bos metin="Hasat kaydı yok." />
          )}
        </Kart>

        <Kart baslik="Kalite sınıfı dağılımı">
          {kalite.length ? (
            <Grafik
              yukseklik={280}
              secenek={{
                tooltip: { trigger: 'item' },
                series: [
                  {
                    type: 'pie',
                    radius: ['45%', '70%'],
                    data: kalite.map((k, i) => ({
                      name: String(k.sinif),
                      value: n(k.kg),
                      itemStyle: { color: RENK[i % RENK.length] },
                    })),
                  },
                ],
              }}
            />
          ) : (
            <Bos metin="Kalite verisi yok." />
          )}
        </Kart>
      </div>

      <Kart
        baslik="Parsel verimi"
        aciklama="Ham kilogram yanıltır; dekar başına verim karşılaştırılabilir ölçüdür"
        govdeSinif="p-0"
      >
        {parseller.length ? (
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Parsel</th>
                  <th>Bağ</th>
                  <th className="text-right">Alan (da)</th>
                  <th className="text-right">Üzüm (kg)</th>
                  <th className="text-right">kg / dekar</th>
                  <th className="text-right">kg / asma</th>
                  <th className="text-right">Ort. Brix</th>
                  <th className="text-right">Çürük %</th>
                </tr>
              </thead>
              <tbody>
                {parseller.map((p) => (
                  <tr key={metin(p.kod)}>
                    <td>
                      <span className="font-medium">{metin(p.ad)}</span>{' '}
                      <span style={{ color: 'var(--metin-2)' }}>{metin(p.kod)}</span>
                    </td>
                    <td>{metin(p.bag)}</td>
                    <td className="text-right">{deger(nOrNull(p.alan_da), (n) => sayi(n, 1))}</td>
                    <td className="text-right">{sayi(n(p.kg), 0)}</td>
                    <td className="text-right font-medium">
                      {deger(nOrNull(p.kg_dekar), (n) => sayi(n, 0))}
                    </td>
                    <td className="text-right">{deger(nOrNull(p.kg_asma), (n) => sayi(n, 2))}</td>
                    <td className="text-right">{deger(nOrNull(p.ort_brix), (n) => sayi(n, 1))}</td>
                    <td className="text-right">
                      {deger(nOrNull(p.ort_curuk_yuzde), (n) => sayi(n, 1))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Bos metin="Parsel bazlı hasat kaydı yok." ipucu="Üzüm kabulünde parsel seçilmemiş olabilir." />
        )}
      </Kart>

      <Kart baslik="Çeşit bazında olgunluk" aciklama="Ortalama Brix, hedef aralıkla karşılaştırmalı" govdeSinif="p-0">
        {cesitler.length ? (
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Çeşit</th>
                  <th className="text-right">Üzüm (kg)</th>
                  <th className="text-right">Ort. Brix</th>
                  <th>Hedef</th>
                  <th>Durum</th>
                </tr>
              </thead>
              <tbody>
                {cesitler.map((c) => (
                  <tr key={metin(c.ad)}>
                    <td className="font-medium">{metin(c.ad)}</td>
                    <td className="text-right">{sayi(n(c.kg), 0)}</td>
                    <td className="text-right">{deger(nOrNull(c.ort_brix), (n) => sayi(n, 1))}</td>
                    <td>{metin(c.hedef_brix)}</td>
                    <td>
                      {c.hedefte_mi === null || c.hedefte_mi === undefined ? (
                        '—'
                      ) : (
                        <Rozet seviye={c.hedefte_mi ? 'dusuk' : 'uyari'}>
                          {c.hedefte_mi ? 'Hedefte' : 'Hedef dışı'}
                        </Rozet>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Bos metin="Çeşit verisi yok." />
        )}
      </Kart>
    </div>
  )
}

/* -------------------------------------------------------------------- fire */
function FireGorunumu({ v }: { v: Kayit }) {
  const ozet = obj(v.ozet)
  const huni = list(v.huni)
  const kayiplar = list(v.kayiplar)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Gosterge etiket="Üzüm" deger={`${sayi(ozet.uzum_kg ?? 0, 0)} kg`} />
        <Gosterge etiket="Şıra" deger={`${sayi(ozet.sira_l ?? 0, 0)} L`} />
        <Gosterge
          etiket="Şıra verimi"
          deger={deger(nOrNull(ozet.sira_verimi_l_kg), (n) => `${sayi(n, 3)} L/kg`)}
          ipucu="Sektör aralığı: 0,65–0,75"
        />
        <Gosterge
          etiket="Toplam kayıp"
          deger={`${sayi(ozet.toplam_kayip_l ?? 0, 1)} L`}
          ipucu={`${sayi(ozet.fire_sise ?? 0, 0)} fire şişe`}
        />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Kart baslik="Üzümden şişeye" aciklama="Aşamalar arası hacim akışı">
          <Grafik
            yukseklik={300}
            secenek={{
              tooltip: { trigger: 'axis' },
              xAxis: { type: 'category', data: huni.map((h) => metin(h.asama)) },
              yAxis: { type: 'value' },
              series: [
                {
                  type: 'bar',
                  data: huni.map((h, i) => ({
                    value: n(h.deger),
                    itemStyle: { color: RENK[i % RENK.length] },
                  })),
                },
              ],
            }}
          />
        </Kart>

        <Kart baslik="Kayıp nerede oluşuyor?" aciklama="En çok para kaybedilen aşama">
          <Grafik
            yukseklik={300}
            secenek={{
              tooltip: { trigger: 'item', formatter: '{b}: {c} L' },
              series: [
                {
                  type: 'pie',
                  radius: ['45%', '70%'],
                  data: kayiplar.map((k, i) => ({
                    name: String(k.asama),
                    value: n(k.litre),
                    itemStyle: { color: RENK[i % RENK.length] },
                  })),
                },
              ],
            }}
          />
        </Kart>
      </div>
    </div>
  )
}

/* ------------------------------------------------------------ fermantasyon */
function FermantasyonGorunumu({ v }: { v: Kayit }) {
  const sure = obj(v.sure)
  const brix = obj(v.brix)
  const durumlar = list(v.durumlar)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Gosterge etiket="Tamamlanan" deger={sayi(sure.tamamlanan ?? 0, 0)} />
        <Gosterge etiket="Ortalama süre" deger={deger(nOrNull(sure.ortalama_gun), (n) => `${sayi(n, 1)} gün`)} />
        <Gosterge
          etiket="Süre aralığı"
          deger={
            sure.en_kisa_gun === null || sure.en_kisa_gun === undefined
              ? '—'
              : `${sayi(sure.en_kisa_gun, 0)}–${sayi(sure.en_uzun_gun ?? 0, 0)} gün`
          }
        />
        <Gosterge
          etiket="Günlük Brix düşüşü"
          deger={deger(nOrNull(brix.gunluk_dusus), (n) => sayi(n, 2))}
        />
      </div>

      <Kart baslik="Durum dağılımı">
        {durumlar.length ? (
          <Grafik
            yukseklik={280}
            secenek={{
              tooltip: { trigger: 'item' },
              series: [
                {
                  type: 'pie',
                  radius: ['45%', '70%'],
                  data: durumlar.map((d, i) => ({
                    name: String(d.durum),
                    value: n(d.adet),
                    itemStyle: { color: RENK[i % RENK.length] },
                  })),
                },
              ],
            }}
          />
        ) : (
          <Bos metin="Fermantasyon kaydı yok." />
        )}
      </Kart>
    </div>
  )
}

/* ------------------------------------------------------------- laboratuvar */
function LaboratuvarGorunumu({ v }: { v: Kayit }) {
  const ozet = obj(v.ozet)
  const aylik = list(v.aylik)
  const parametreler = list(v.parametreler)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-3">
        <Gosterge etiket="Analiz sayısı" deger={sayi(ozet.analiz_sayisi ?? 0, 0)} />
        <Gosterge
          etiket="Spesifikasyon dışı"
          deger={deger(nOrNull(ozet.spec_disi_orani), (n) => yuzde(n * 100))}
          ipucu={`${sayi(ozet.spec_disi ?? 0, 0)} analiz`}
        />
        <Gosterge
          etiket="Ortalama onay süresi"
          deger={deger(nOrNull(ozet.ort_onay_suresi_gun), (n) => `${sayi(n, 1)} gün`)}
        />
      </div>

      <Kart baslik="Aylık spesifikasyon dışı oranı">
        {aylik.length ? (
          <Grafik
            yukseklik={280}
            secenek={{
              tooltip: { trigger: 'axis' },
              xAxis: { type: 'category', data: aylik.map((a) => metin(a.ay)) },
              yAxis: [
                { type: 'value', name: 'Analiz' },
                { type: 'value', name: '%', max: 100 },
              ],
              series: [
                {
                  name: 'Analiz',
                  type: 'bar',
                  data: aylik.map((a) => n(a.analiz)),
                  itemStyle: { color: RENK[3] },
                },
                {
                  name: 'Spec dışı %',
                  type: 'line',
                  yAxisIndex: 1,
                  data: aylik.map((a) => n(a.oran) * 100),
                  itemStyle: { color: RENK[0] },
                },
              ],
            }}
          />
        ) : (
          <Bos metin="Dönemde analiz yok." />
        )}
      </Kart>

      <Kart baslik="Parametre özetleri" govdeSinif="p-0">
        {parametreler.length ? (
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Parametre</th>
                  <th className="text-right">Ortalama</th>
                  <th className="text-right">En az</th>
                  <th className="text-right">En çok</th>
                  <th className="text-right">Ölçüm</th>
                </tr>
              </thead>
              <tbody>
                {parametreler.map((p) => (
                  <tr key={metin(p.ad)}>
                    <td className="font-medium">
                      {metin(p.ad)}{' '}
                      {p.birim ? (
                        <span style={{ color: 'var(--metin-2)' }}>{metin(p.birim)}</span>
                      ) : null}
                    </td>
                    <td className="text-right">{sayi(n(p.ortalama), 3)}</td>
                    <td className="text-right">{sayi(n(p.en_az), 3)}</td>
                    <td className="text-right">{sayi(n(p.en_cok), 3)}</td>
                    <td className="text-right">{sayi(n(p.olcum), 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Bos metin="Parametre ölçümü yok." />
        )}
      </Kart>
    </div>
  )
}

/* ---------------------------------------------------------------- şişeleme */
function SiselemeGorunumu({ v }: { v: Kayit }) {
  const ozet = obj(v.ozet)
  const aylik = list(v.aylik)
  const ambalaj = list(v.ambalaj)
  const hatlar = list(v.hatlar)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Gosterge etiket="Üretilen şişe" deger={sayi(ozet.uretilen_sise ?? 0, 0)} />
        <Gosterge etiket="Planlanan" deger={sayi(ozet.planlanan_sise ?? 0, 0)} />
        <Gosterge etiket="Verim" deger={deger(nOrNull(ozet.verim_orani), (n) => yuzde(n * 100))} />
        <Gosterge
          etiket="Fire oranı"
          deger={deger(nOrNull(ozet.fire_orani), (n) => yuzde(n * 100))}
          ipucu={`${sayi(ozet.fire_sise ?? 0, 0)} şişe`}
        />
      </div>

      <Kart baslik="Aylık üretim">
        {aylik.length ? (
          <Grafik
            yukseklik={280}
            secenek={{
              tooltip: { trigger: 'axis' },
              xAxis: { type: 'category', data: aylik.map((a) => metin(a.ay)) },
              yAxis: { type: 'value', name: 'Şişe' },
              series: [
                { type: 'bar', data: aylik.map((a) => n(a.sise)), itemStyle: { color: RENK[0] } },
              ],
            }}
          />
        ) : (
          <Bos metin="Tamamlanmış şişeleme emri yok." />
        )}
      </Kart>

      <div className="grid gap-5 lg:grid-cols-2">
        <Kart baslik="Ambalaj kırılımı">
          {ambalaj.length ? (
            <Grafik
              yukseklik={260}
              secenek={{
                tooltip: { trigger: 'item' },
                series: [
                  {
                    type: 'pie',
                    radius: ['45%', '70%'],
                    data: ambalaj.map((a, i) => ({
                      name: `${metin(a.hacim_ml)} ml`,
                      value: n(a.sise),
                      itemStyle: { color: RENK[i % RENK.length] },
                    })),
                  },
                ],
              }}
            />
          ) : (
            <Bos metin="Ambalaj verisi yok." />
          )}
        </Kart>

        <Kart baslik="Hat karşılaştırması" govdeSinif="p-0">
          {hatlar.length ? (
            <div className="overflow-x-auto">
              <table className="tablo">
                <thead>
                  <tr>
                    <th>Hat</th>
                    <th className="text-right">Üretilen</th>
                    <th className="text-right">Fire</th>
                    <th className="text-right">Fire oranı</th>
                  </tr>
                </thead>
                <tbody>
                  {hatlar.map((h) => (
                    <tr key={metin(h.hat)}>
                      <td className="font-medium">{metin(h.hat)}</td>
                      <td className="text-right">{sayi(n(h.sise), 0)}</td>
                      <td className="text-right">{sayi(n(h.fire), 0)}</td>
                      <td className="text-right">
                        {deger(nOrNull(h.fire_orani), (n) => yuzde(n * 100))}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Bos metin="Hat verisi yok." />
          )}
        </Kart>
      </div>
    </div>
  )
}

/* -------------------------------------------------------------------- fıçı */
function FiciGorunumu({ v }: { v: Kayit }) {
  const ozet = obj(v.ozet)
  const yas = list(v.yas_dagilimi)
  const kullanim = list(v.kullanim_dagilimi)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Gosterge etiket="Fıçı sayısı" deger={sayi(ozet.fici_sayisi ?? 0, 0)} />
        <Gosterge etiket="Kapasite" deger={`${sayi(ozet.toplam_kapasite_l ?? 0, 0)} L`} />
        <Gosterge etiket="Doluluk" deger={deger(nOrNull(ozet.doluluk_orani), (n) => yuzde(n * 100))} />
        <Gosterge
          etiket="Buharlaşma kaybı"
          deger={`${sayi(ozet.toplam_kayip_l ?? 0, 1)} L`}
          ipucu="Angel's share"
        />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Kart baslik="Üretim yılına göre dağılım">
          {yas.length ? (
            <Grafik
              yukseklik={280}
              secenek={{
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: yas.map((y) => (y.yas === null || y.yas === undefined ? '—' : `${metin(y.yas)} yaş`)) },
                yAxis: { type: 'value', name: 'Adet' },
                series: [{ type: 'bar', data: yas.map((y) => n(y.adet)), itemStyle: { color: RENK[1] } }],
              }}
            />
          ) : (
            <Bos metin="Fıçı kaydı yok." />
          )}
        </Kart>

        <Kart baslik="Kullanım sayısı" aciklama="Kaçıncı dolum — kalite ve maliyet göstergesi">
          {kullanim.length ? (
            <Grafik
              yukseklik={280}
              secenek={{
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: kullanim.map((k) => `${metin(k.dolum_sayisi)}.`) },
                yAxis: { type: 'value', name: 'Adet' },
                series: [
                  { type: 'bar', data: kullanim.map((k) => n(k.adet)), itemStyle: { color: RENK[4] } },
                ],
              }}
            />
          ) : (
            <Bos metin="Kullanım verisi yok." />
          )}
        </Kart>
      </div>
    </div>
  )
}

/* -------------------------------------------------------------------- stok */
function StokGorunumu({ v }: { v: Kayit }) {
  const encok = list(v.en_cok_tuketilen)
  const olu = list(v.hareketsiz)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-3">
        <Gosterge etiket="Aktif kalem" deger={sayi((nOrNull(v.kalem_sayisi)) ?? 0, 0)} />
        <Gosterge
          etiket="Hareketsiz kalem"
          deger={sayi((nOrNull(v.hareketsiz_sayisi)) ?? 0, 0)}
          ipucu="Dönemde hiç çıkış olmadı"
        />
        <Gosterge etiket="Dönem" deger={`${sayi((nOrNull(v.gun)) ?? 0, 0)} gün`} />
      </div>

      <Kart baslik="En çok tüketilen kalemler" govdeSinif="p-0">
        {encok.length ? (
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Kalem</th>
                  <th>Kategori</th>
                  <th className="text-right">Dönem çıkışı</th>
                  <th className="text-right">Günlük ort.</th>
                  <th>Son hareket</th>
                </tr>
              </thead>
              <tbody>
                {encok.map((k) => (
                  <tr key={metin(k.kod)}>
                    <td>
                      <span className="font-medium">{metin(k.ad)}</span>{' '}
                      <span style={{ color: 'var(--metin-2)' }}>{metin(k.kod)}</span>
                    </td>
                    <td>{metin(k.kategori)}</td>
                    <td className="text-right">
                      {sayi(n(k.donem_cikis), 2)} {metin(k.birim)}
                    </td>
                    <td className="text-right">{deger(nOrNull(k.gunluk_ortalama), (n) => sayi(n, 3))}</td>
                    <td>{k.son_hareket ? String(k.son_hareket).slice(0, 10) : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Bos metin="Dönemde stok hareketi yok." />
        )}
      </Kart>

      {olu.length > 0 && (
        <Kart
          baslik="Hareketsiz stok"
          aciklama="Dönem boyunca hiç çıkış olmayan kalemler — bağlı sermaye"
          govdeSinif="p-0"
        >
          <div className="overflow-x-auto">
            <table className="tablo">
              <thead>
                <tr>
                  <th>Kalem</th>
                  <th>Kategori</th>
                  <th>Son hareket</th>
                </tr>
              </thead>
              <tbody>
                {olu.map((k) => (
                  <tr key={metin(k.kod)}>
                    <td>
                      <span className="font-medium">{metin(k.ad)}</span>{' '}
                      <span style={{ color: 'var(--metin-2)' }}>{metin(k.kod)}</span>
                    </td>
                    <td>{metin(k.kategori)}</td>
                    <td>{k.son_hareket ? String(k.son_hareket).slice(0, 10) : 'Hiç'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Kart>
      )}
    </div>
  )
}

/* ------------------------------------------------------------------- bakım */
function BakimGorunumu({ v }: { v: Kayit }) {
  const turler = list(v.turler)
  const ekipmanlar = list(v.ekipmanlar)
  const cip = obj(v.cip)

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-3">
        <Gosterge
          etiket="Geciken bakım"
          deger={sayi((nOrNull(v.geciken_bakim)) ?? 0, 0)}
          ipucu="Planlanan tarihi geçmiş ekipman"
        />
        <Gosterge etiket="CIP kaydı" deger={sayi(cip.kayit ?? 0, 0)} />
        <Gosterge
          etiket="CIP doğrulama"
          deger={deger(nOrNull(cip.dogrulama_orani), (n) => yuzde(n * 100))}
          ipucu="Gıda güvenliği denetimi"
        />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Kart baslik="Duruş kaynakları" aciklama="Bakım türüne göre toplam duruş">
          {turler.length ? (
            <Grafik
              yukseklik={280}
              secenek={{
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: turler.map((t) => metin(t.tur)) },
                yAxis: { type: 'value', name: 'dakika' },
                series: [
                  {
                    type: 'bar',
                    data: turler.map((t) => n(t.durus_dakika)),
                    itemStyle: { color: RENK[0] },
                  },
                ],
              }}
            />
          ) : (
            <Bos metin="Bakım kaydı yok." />
          )}
        </Kart>

        <Kart baslik="En çok duran ekipman" govdeSinif="p-0">
          {ekipmanlar.length ? (
            <div className="overflow-x-auto">
              <table className="tablo">
                <thead>
                  <tr>
                    <th>Ekipman</th>
                    <th className="text-right">Kayıt</th>
                    <th className="text-right">Duruş (dk)</th>
                  </tr>
                </thead>
                <tbody>
                  {ekipmanlar.map((e) => (
                    <tr key={metin(e.kod)}>
                      <td>
                        <span className="font-medium">{metin(e.ad)}</span>{' '}
                        <span style={{ color: 'var(--metin-2)' }}>{metin(e.kod)}</span>
                      </td>
                      <td className="text-right">{sayi(n(e.kayit), 0)}</td>
                      <td className="text-right">{sayi(n(e.durus_dakika), 0)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Bos metin="Ekipman bakım kaydı yok." />
          )}
        </Kart>
      </div>
    </div>
  )
}
