import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import clsx from 'clsx'
import { AlertTriangle, Coins, Send, ShieldCheck, Sparkles } from 'lucide-react'
import { type FormEvent, useEffect, useRef, useState } from 'react'
import { Alan, Bos, HataKutusu, Kart, Kip, Rozet, SayfaBasligi, Yukleniyor } from '@/components/Ortak'
import { api, hataMesaji } from '@/lib/api'
import { goreliZaman, sayi } from '@/lib/bicim'
import { useSecenekler } from '@/lib/hooks'

interface Saglayici {
  provider_key: string
  display_name: string
  enabled: boolean
  default_model: string
  privacy_level: string
  last_status: string
  has_api_key: boolean
  requires_api_key: boolean
  cached_models: { id: string; label?: string }[]
}

interface Mesaj {
  id: number
  role: string
  content: string
  model: string | null
  provider_key: string | null
  input_tokens: number
  output_tokens: number
  latency_ms: number | null
  created_at: string
  error: string | null
}

const GOREVLER = [
  ['saraphane_danismani', 'Şaraphane danışmanı'],
  ['veri_analisti', 'Veri analisti'],
  ['rapor_yazari', 'Rapor yazarı'],
  ['kalite_kontrol', 'Kalite kontrol yardımcısı'],
  ['kod_gelistirici', 'Kod geliştirici'],
  ['hata_teshis', 'Hata teşhis uzmanı'],
  ['dokumantasyon', 'Dokümantasyon yazarı'],
  ['genel', 'Genel'],
] as const

const ANALIZLER = [
  ['stok_tahmin', 'Stok tükenme tahmini'],
  ['bakim_tahmin', 'Bakım zamanı tahmini'],
  ['rapor', 'Doğal dil raporu'],
] as const

export default function YapayZeka() {
  const istemci = useQueryClient()
  const [gorev, setGorev] = useState<string>('saraphane_danismani')
  const [saglayiciKod, setSaglayiciKod] = useState('')
  const [model, setModel] = useState('')
  const [mesaj, setMesaj] = useState('')
  const [konusmaId, setKonusmaId] = useState<number | null>(null)
  const [partiler, setPartiler] = useState<number[]>([])
  const [panoEkle, setPanoEkle] = useState(false)
  const [ragKullan, setRagKullan] = useState(false)
  const [kapsamAcik, setKapsamAcik] = useState(false)
  const [kapsam, setKapsam] = useState<Record<string, unknown> | null>(null)
  const [hata, setHata] = useState('')
  const kaydirmaRef = useRef<HTMLDivElement>(null)

  const partiSecenek = useSecenekler('/lots', 'code')

  const saglayicilar = useQuery({
    queryKey: ['/ai/providers'],
    queryFn: async () => (await api.get<Saglayici[]>('/ai/providers')).data,
  })

  const konusmalar = useQuery({
    queryKey: ['/ai/conversations'],
    queryFn: async () => (await api.get<Record<string, unknown>[]>('/ai/conversations')).data,
  })

  const mesajlar = useQuery({
    queryKey: ['/ai/conversations', konusmaId, 'messages'],
    queryFn: async () =>
      (await api.get<Mesaj[]>(`/ai/conversations/${konusmaId}/messages`)).data,
    enabled: !!konusmaId,
  })

  const kullanim = useQuery({
    queryKey: ['/ai/usage'],
    queryFn: async () => (await api.get('/ai/usage')).data,
  })

  useEffect(() => {
    kaydirmaRef.current?.scrollTo({ top: kaydirmaRef.current.scrollHeight, behavior: 'smooth' })
  }, [mesajlar.data])

  const aktifSaglayici = saglayicilar.data?.find(
    (s) => s.provider_key === (saglayiciKod || saglayicilar.data?.[0]?.provider_key),
  )
  const harici = aktifSaglayici ? aktifSaglayici.privacy_level !== 'yerel_only' : false

  function govdeYap(onayla = false) {
    return {
      message: mesaj,
      conversation_id: konusmaId ?? undefined,
      provider_key: saglayiciKod || undefined,
      model: model || undefined,
      task_kind: gorev,
      context_lot_ids: partiler,
      include_dashboard: panoEkle,
      use_rag: ragKullan,
      confirm_external_share: onayla,
    }
  }

  const gonder = useMutation({
    mutationFn: async (onayla: boolean) => (await api.post('/ai/chat', govdeYap(onayla))).data,
    onSuccess: (veri) => {
      setKonusmaId(veri.conversation_id)
      setMesaj('')
      setKapsamAcik(false)
      void istemci.invalidateQueries({ queryKey: ['/ai/conversations'] })
      void istemci.invalidateQueries({ queryKey: ['/ai/usage'] })
    },
    onError: (err) => setHata(hataMesaji(err)),
  })

  const analiz = useMutation({
    mutationFn: async (tur: string) =>
      (await api.post('/ai/insights', { kind: tur, use_llm: tur === 'rapor', provider_key: saglayiciKod || undefined }))
        .data,
    onError: (err) => setHata(hataMesaji(err)),
  })

  async function kapsamGoster(e: FormEvent) {
    e.preventDefault()
    setHata('')
    if (!mesaj.trim()) return
    // Yerel sağlayıcıda veri makineden çıkmaz; doğrudan gönder.
    if (!harici || (partiler.length === 0 && !panoEkle)) {
      gonder.mutate(true)
      return
    }
    try {
      const { data } = await api.post('/ai/data-scope-preview', govdeYap())
      setKapsam(data)
      setKapsamAcik(true)
    } catch (err) {
      setHata(hataMesaji(err))
    }
  }

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Yapay Zekâ Çalışma Merkezi"
        aciklama="Yerel model (LM Studio), Claude ve NVIDIA sağlayıcıları tek arayüzde"
      />

      {hata && <HataKutusu mesaj={hata} onKapat={() => setHata('')} />}

      <div className="grid gap-5 xl:grid-cols-[300px_1fr]">
        {/* --------------------------------------------------------- sol panel */}
        <div className="space-y-4">
          <Kart baslik="Sağlayıcı ve görev">
            <div className="space-y-3">
              <Alan etiket="Sağlayıcı">
                <select
                  className="girdi"
                  value={saglayiciKod}
                  onChange={(e) => {
                    setSaglayiciKod(e.target.value)
                    setModel('')
                  }}
                >
                  <option value="">Otomatik (göreve göre)</option>
                  {saglayicilar.data?.map((s) => (
                    <option key={s.provider_key} value={s.provider_key} disabled={!s.enabled}>
                      {s.display_name}
                      {s.privacy_level === 'yerel_only' ? ' 🔒' : ''}
                      {!s.enabled ? ' (kapalı)' : ''}
                    </option>
                  ))}
                </select>
              </Alan>

              {aktifSaglayici && (aktifSaglayici.cached_models?.length ?? 0) > 0 && (
                <Alan etiket="Model">
                  <select className="girdi" value={model} onChange={(e) => setModel(e.target.value)}>
                    <option value="">Varsayılan ({aktifSaglayici.default_model || '—'})</option>
                    {aktifSaglayici.cached_models.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.label ?? m.id}
                      </option>
                    ))}
                  </select>
                </Alan>
              )}

              <Alan etiket="Görev türü">
                <select className="girdi" value={gorev} onChange={(e) => setGorev(e.target.value)}>
                  {GOREVLER.map(([k, ad]) => (
                    <option key={k} value={k}>
                      {ad}
                    </option>
                  ))}
                </select>
              </Alan>

              {aktifSaglayici && (
                <div
                  className={clsx(
                    'flex items-start gap-2 rounded-lg p-2 text-xs',
                    harici ? 'bg-amber-500/10 text-amber-700 dark:text-amber-300' : 'bg-emerald-500/10 text-emerald-700 dark:text-emerald-300',
                  )}
                >
                  {harici ? (
                    <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  ) : (
                    <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  )}
                  <span>
                    {harici
                      ? 'Harici bulut sağlayıcı. Şaraphane verisi gönderilmeden önce kapsam onayınız istenir.'
                      : 'Yerel model — veriler bilgisayardan çıkmaz.'}
                  </span>
                </div>
              )}
            </div>
          </Kart>

          <Kart baslik="Veri bağlamı" aciklama="Modele verilecek şaraphane kayıtları">
            <div className="space-y-3">
              <Alan etiket="Partiler">
                <select
                  className="girdi"
                  multiple
                  size={5}
                  value={partiler.map(String)}
                  onChange={(e) =>
                    setPartiler([...e.target.selectedOptions].map((o) => Number(o.value)))
                  }
                >
                  {partiSecenek.data?.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.ad} — {String(p.ham.name)}
                    </option>
                  ))}
                </select>
              </Alan>
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={panoEkle} onChange={(e) => setPanoEkle(e.target.checked)} />
                İşletme genel durumunu ekle
              </label>
              <label className="flex items-center gap-2 text-sm">
                <input type="checkbox" checked={ragKullan} onChange={(e) => setRagKullan(e.target.checked)} />
                Doküman araması (RAG) kullan
              </label>
            </div>
          </Kart>

          <Kart baslik="Hazır analizler">
            <div className="space-y-2">
              {ANALIZLER.map(([k, ad]) => (
                <button
                  key={k}
                  type="button"
                  className="dugme dugme-ikincil w-full justify-start text-xs"
                  onClick={() => analiz.mutate(k)}
                  disabled={analiz.isPending}
                >
                  <Sparkles className="h-3.5 w-3.5" /> {ad}
                </button>
              ))}
            </div>
            {analiz.data && (
              <div className="mt-3 rounded-lg border p-3" style={{ borderColor: 'var(--kenar)' }}>
                <div className="mb-1 flex items-center gap-2">
                  <Rozet seviye={analiz.data.severity}>{analiz.data.severity}</Rozet>
                  <span className="text-xs font-medium">{analiz.data.title}</span>
                </div>
                <p className="text-xs">{analiz.data.summary}</p>
                {analiz.data.llm_commentary && (
                  <p className="mt-2 whitespace-pre-wrap text-xs" style={{ color: 'var(--metin-2)' }}>
                    {analiz.data.llm_commentary}
                  </p>
                )}
              </div>
            )}
          </Kart>

          {kullanim.data && (
            <Kart
              baslik={
                <span className="flex items-center gap-1.5">
                  <Coins className="h-4 w-4" /> Kullanım (30 gün)
                </span>
              }
            >
              <div className="space-y-1 text-xs">
                <p>
                  Toplam istek: <strong>{kullanim.data.total_requests}</strong>
                </p>
                <p>
                  Token: <strong>{sayi(kullanim.data.total_input_tokens, 0)}</strong> giriş /{' '}
                  <strong>{sayi(kullanim.data.total_output_tokens, 0)}</strong> çıkış
                </p>
                <p>
                  Tahmini maliyet:{' '}
                  <strong>${kullanim.data.total_cost_usd?.toFixed(4) ?? '0.0000'}</strong>
                </p>
                {kullanim.data.by_provider?.map((p: Record<string, unknown>) => (
                  <p key={String(p.provider_key)} style={{ color: 'var(--metin-2)' }}>
                    {String(p.display_name)}: {String(p.requests)} istek
                    {Number(p.failed) > 0 && ` (${String(p.failed)} hata)`}
                  </p>
                ))}
              </div>
            </Kart>
          )}
        </div>

        {/* -------------------------------------------------------- sohbet */}
        <div className="space-y-4">
          <Kart
            baslik="Sohbet"
            aciklama={
              konusmaId
                ? `Konuşma #${konusmaId}`
                : 'Yeni bir görev başlatın — yanıtlar karar destek amaçlıdır'
            }
            sag={
              <select
                className="girdi w-auto py-1 text-xs"
                value={konusmaId ?? ''}
                onChange={(e) => setKonusmaId(e.target.value ? Number(e.target.value) : null)}
              >
                <option value="">Yeni konuşma</option>
                {konusmalar.data?.map((k) => (
                  <option key={String(k.id)} value={String(k.id)}>
                    {String(k.title).slice(0, 40)}
                  </option>
                ))}
              </select>
            }
            govdeSinif="p-0"
          >
            <div ref={kaydirmaRef} className="max-h-[52vh] min-h-64 space-y-3 overflow-y-auto p-4">
              {!konusmaId ? (
                <Bos
                  metin="Henüz konuşma seçilmedi."
                  ipucu="Aşağıdan bir soru yazarak başlayın. Sağlayıcı kapalıysa sistem sizi bilgilendirir; uygulama çalışmaya devam eder."
                />
              ) : mesajlar.isLoading ? (
                <Yukleniyor />
              ) : (
                mesajlar.data?.map((m) => (
                  <div
                    key={m.id}
                    className={clsx('flex', m.role === 'user' ? 'justify-end' : 'justify-start')}
                  >
                    <div
                      className={clsx(
                        'max-w-[85%] rounded-xl px-3 py-2 text-sm',
                        m.role === 'user'
                          ? 'bg-[var(--vurgu)] text-[var(--vurgu-yazi)]'
                          : 'border',
                      )}
                      style={
                        m.role === 'user'
                          ? undefined
                          : { borderColor: 'var(--kenar)', background: 'var(--yuzey-3)' }
                      }
                    >
                      <p className="whitespace-pre-wrap">{m.content || m.error}</p>
                      {m.role === 'assistant' && (
                        <p className="mt-1.5 text-[10px] opacity-70">
                          {m.model} · {m.input_tokens + m.output_tokens} token
                          {m.latency_ms ? ` · ${(m.latency_ms / 1000).toFixed(1)} sn` : ''} ·{' '}
                          {goreliZaman(m.created_at)}
                        </p>
                      )}
                    </div>
                  </div>
                ))
              )}
              {gonder.isPending && <Yukleniyor metin="Model yanıtlıyor…" />}
            </div>

            <form
              onSubmit={kapsamGoster}
              className="flex gap-2 border-t p-3"
              style={{ borderColor: 'var(--kenar)' }}
            >
              <textarea
                className="girdi resize-none"
                rows={2}
                placeholder="Örn: PRT-2025-0002 partisinde uçucu asitlik yükseliyor, ne yapmalıyım?"
                value={mesaj}
                onChange={(e) => setMesaj(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                    e.preventDefault()
                    void kapsamGoster(e as unknown as FormEvent)
                  }
                }}
              />
              <button
                type="submit"
                className="dugme dugme-birincil self-end"
                disabled={gonder.isPending || !mesaj.trim()}
              >
                <Send className="h-4 w-4" /> Gönder
              </button>
            </form>
          </Kart>

          <p className="text-[11px]" style={{ color: 'var(--metin-2)' }}>
            Yapay zekâ çıktıları <strong>karar destek</strong> niteliğindedir. Kritik üretim
            değerleri yapay zekâ tarafından değiştirilemez; her değişiklik yetkili kullanıcı onayı
            gerektirir.
          </p>
        </div>
      </div>

      {/* --------------------------------------------------- veri kapsamı onayı */}
      <Kip acik={kapsamAcik} baslik="Gönderilecek veri kapsamı" onKapat={() => setKapsamAcik(false)} genis>
        {kapsam && (
          <div className="space-y-4">
            <div className="rounded-lg border border-amber-500/40 bg-amber-500/10 p-3 text-sm text-amber-800 dark:text-amber-200">
              <p className="font-medium">{kapsam.provider_name as string}</p>
              <p className="mt-1 text-xs">{kapsam.warning_tr as string}</p>
            </div>

            <table className="tablo">
              <thead>
                <tr>
                  <th>Tür</th>
                  <th>Kod</th>
                  <th>Ad</th>
                  <th>Gönderilecek alanlar</th>
                </tr>
              </thead>
              <tbody>
                {(kapsam.items as Record<string, string>[]).map((i, idx) => (
                  <tr key={idx}>
                    <td>{i.tur}</td>
                    <td className="font-mono text-xs">{i.kod}</td>
                    <td>{i.ad}</td>
                    <td className="text-xs">{i.alanlar}</td>
                  </tr>
                ))}
              </tbody>
            </table>

            <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
              Yaklaşık {sayi(kapsam.approx_chars as number, 0)} karakter gönderilecek. Hassas veriler
              için yerel modeli (LM Studio) tercih edebilirsiniz.
            </p>

            <div className="flex justify-end gap-2">
              <button type="button" className="dugme dugme-ikincil" onClick={() => setKapsamAcik(false)}>
                Vazgeç
              </button>
              <button
                type="button"
                className="dugme dugme-birincil"
                onClick={() => gonder.mutate(true)}
                disabled={gonder.isPending}
              >
                Onaylıyorum, gönder
              </button>
            </div>
          </div>
        )}
      </Kip>
    </div>
  )
}
