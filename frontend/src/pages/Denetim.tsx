import { useState } from 'react'
import { Kart, Kip, Rozet, SayfaBasligi } from '@/components/Ortak'
import { Tablo } from '@/components/Tablo'
import { etiket, tarihSaat } from '@/lib/bicim'
import { useListe } from '@/lib/hooks'

interface Kayit {
  id: number
  created_at: string
  username: string | null
  action: string
  entity_type: string
  entity_code: string | null
  summary: string
  before_data: Record<string, unknown> | null
  after_data: Record<string, unknown> | null
  changed_fields: string[] | null
  ip_address: string | null
  request_path: string | null
  request_method: string | null
  ai_provider: string | null
  ai_model: string | null
  agent_task_id: number | null
  severity: string
}

export default function Denetim() {
  const [eylem, setEylem] = useState('')
  const [seviye, setSeviye] = useState('')
  const [secili, setSecili] = useState<Kayit | null>(null)

  const liste = useListe<Kayit>('/audit', {
    action: eylem || undefined,
    severity: seviye || undefined,
  })

  return (
    <div className="space-y-5">
      <SayfaBasligi
        baslik="Denetim Günlüğü"
        aciklama="Kim, neyi, ne zaman değiştirdi · kayıtlar değiştirilemez ve silinemez"
      />

      <Tablo
        sutunlar={[
          { anahtar: 'created_at', baslik: 'Zaman', genislik: '160px', hucre: (r) => tarihSaat(r.created_at) },
          { anahtar: 'username', baslik: 'Kullanıcı', hucre: (r) => r.username ?? 'sistem' },
          { anahtar: 'action', baslik: 'Eylem', hucre: (r) => <Rozet>{etiket(r.action)}</Rozet> },
          { anahtar: 'entity_type', baslik: 'Kayıt türü', gizleKucuk: true },
          { anahtar: 'entity_code', baslik: 'Kod', hucre: (r) => r.entity_code ?? '—' },
          { anahtar: 'summary', baslik: 'Özet' },
          {
            anahtar: 'severity',
            baslik: 'Seviye',
            hucre: (r) => <Rozet seviye={r.severity}>{r.severity}</Rozet>,
          },
          {
            anahtar: 'ai_provider',
            baslik: 'AI',
            gizleKucuk: true,
            hucre: (r) => (r.ai_provider ? `${r.ai_provider}${r.ai_model ? ` · ${r.ai_model}` : ''}` : '—'),
          },
        ]}
        satirlar={liste.satirlar}
        yukleniyor={liste.isLoading}
        toplam={liste.toplam}
        sayfa={liste.sayfa}
        sayfaBoyu={liste.sayfaBoyu}
        onSayfa={liste.setSayfa}
        onSatirTikla={(r) => setSecili(r)}
        bosMetin="Denetim kaydı yok."
        ustBar={
          <>
            <select
              className="girdi w-auto"
              value={eylem}
              onChange={(e) => setEylem(e.target.value)}
              aria-label="Eylem"
            >
              <option value="">Tüm eylemler</option>
              {[
                'olustur',
                'guncelle',
                'sil',
                'giris',
                'cikis',
                'giris_basarisiz',
                'onay',
                'red',
                'disa_aktar',
                'ai_istek',
                'ai_oneri',
                'terminal_komut',
                'terminal_onay',
                'terminal_red',
                'terminal_geri_al',
                'ayar_degisikligi',
                'izinsiz_erisim',
              ].map((a) => (
                <option key={a} value={a}>
                  {etiket(a)}
                </option>
              ))}
            </select>
            <select
              className="girdi w-auto"
              value={seviye}
              onChange={(e) => setSeviye(e.target.value)}
              aria-label="Seviye"
            >
              <option value="">Tüm seviyeler</option>
              <option value="bilgi">Bilgi</option>
              <option value="uyari">Uyarı</option>
              <option value="kritik">Kritik</option>
            </select>
          </>
        }
      />

      <Kart baslik="Değişmezlik ilkesi">
        <p className="text-xs" style={{ color: 'var(--metin-2)' }}>
          Denetim kayıtları üzerinde güncelleme veya silme uç noktası bulunmaz; silme denemesi
          <code className="mx-1">405 Method Not Allowed</code> ile reddedilir. Parola, API anahtarı ve
          belirteç gibi gizli değerler kaydedilmeden önce otomatik maskelenir.
        </p>
      </Kart>

      <Kip
        acik={secili !== null}
        baslik={`Denetim kaydı #${secili?.id ?? ''}`}
        onKapat={() => setSecili(null)}
        genis
      >
        {secili && (
          <div className="space-y-3 text-sm">
            <div className="grid gap-2 sm:grid-cols-2">
              {[
                ['Zaman', tarihSaat(secili.created_at)],
                ['Kullanıcı', secili.username ?? 'sistem'],
                ['Eylem', etiket(secili.action)],
                ['Kayıt', `${secili.entity_type}${secili.entity_code ? ` · ${secili.entity_code}` : ''}`],
                ['IP adresi', secili.ip_address ?? '—'],
                ['İstek', `${secili.request_method ?? ''} ${secili.request_path ?? ''}`],
              ].map(([ad, deger]) => (
                <div key={ad}>
                  <p className="text-[11px]" style={{ color: 'var(--metin-2)' }}>
                    {ad}
                  </p>
                  <p>{deger}</p>
                </div>
              ))}
            </div>

            <p className="rounded-lg p-2" style={{ background: 'var(--yuzey-3)' }}>
              {secili.summary}
            </p>

            {secili.changed_fields?.length ? (
              <div>
                <p className="mb-1 text-xs font-medium">Değişen alanlar</p>
                <p className="font-mono text-xs">{secili.changed_fields.join(', ')}</p>
              </div>
            ) : null}

            <div className="grid gap-3 lg:grid-cols-2">
              {(
                [
                  ['Önceki değer', secili.before_data],
                  ['Sonraki değer', secili.after_data],
                ] as const
              ).map(([ad, veri]) =>
                veri ? (
                  <div key={ad}>
                    <p className="mb-1 text-xs font-medium">{ad}</p>
                    <pre
                      className="max-h-64 overflow-auto rounded-lg p-2 text-[11px]"
                      style={{ background: 'var(--yuzey-3)' }}
                    >
                      {JSON.stringify(veri, null, 2)}
                    </pre>
                  </div>
                ) : null,
              )}
            </div>
          </div>
        )}
      </Kip>
    </div>
  )
}
