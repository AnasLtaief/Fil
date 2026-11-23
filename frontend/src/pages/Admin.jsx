import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { ErrorNote, Loading, PageHeader } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

function describeCondition(def, t) {
  const parts = (def.when.all || def.when.any || []).map((c) => {
    if (c.rules) return c.rules.join(' + ')
    let v = c.value
    if (c.field === 'category') v = t(`categories.${v}`)
    if (c.field === 'tags') v = t(`tags.${v}`)
    if (c.field === 'self_urgency') v = t(`urgency.${v}`)
    return `${t(`fields.${c.field}`)} ${t(`ops.${c.op}`)} ${v}`
  })
  return parts.join(def.when.any ? ` · ${t('admin.or')} · ` : ` · ${t('admin.and')} · `)
}

function describeEffect(def, t) {
  const out = []
  if (def.suggest) {
    out.push(def.suggest.category === '@category' ? t('fields.category') : t(`categories.${def.suggest.category}`))
  }
  if (def.urgency) out.push(t('why.setsUrgency', { u: t(`urgency.${def.urgency}`) }))
  if (def.raise_urgency) out.push(t('why.raises', { n: def.raise_urgency }))
  for (const f of def.flags || []) out.push(t(`flags.${f}`))
  return out.join(' · ')
}

export function Rules() {
  const { t } = useI18n()
  const [rules, setRules] = useState(null)
  const load = () => api('/admin/rules').then(setRules)
  useEffect(() => { load() }, [])
  const toggle = async (r) => { await api(`/admin/rules/${r.code}`, { method: 'PATCH', body: { active: !r.active } }); load() }

  return (
    <>
      <PageHeader title={t('admin.rulesTitle')} subtitle={t('admin.rulesSubtitle')} />
      <p className="notice">{t('admin.placeholder')}</p>
      {!rules ? <Loading /> : (
        <div className="card table-card">
          <table className="table">
            <thead><tr><th>ID</th><th>{t('admin.condition')}</th><th>{t('admin.effect')}</th><th>{t('common.status')}</th><th /></tr></thead>
            <tbody>
              {rules.map((r) => (
                <tr key={r.code} className={r.active ? '' : 'row-muted'}>
                  <td><span className="rule-code">{r.code}</span> <span className="tiny muted">{t('admin.version', { n: r.version })}</span><div className="small"><strong>{t(`rules.${r.code}`)}</strong></div></td>
                  <td className="small">{describeCondition(r.definition, t)}</td>
                  <td className="small">{describeEffect(r.definition, t)}</td>
                  <td>{r.active ? <span className="badge status-closed">{t('admin.active')}</span> : <span className="badge">{t('admin.inactive')}</span>}</td>
                  <td><button type="button" className="ghost small" onClick={() => toggle(r)}>{r.active ? t('admin.disable') : t('admin.enable')}</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}

export function Resources() {
  const { t, resName } = useI18n()
  const [rows, setRows] = useState(null)
  const load = () => api('/admin/resources').then(setRows)
  useEffect(() => { load() }, [])
  const toggle = async (r) => { await api(`/admin/resources/${r.id}`, { method: 'PATCH', body: { active: !r.active } }); load() }

  return (
    <>
      <PageHeader title={t('admin.resourcesTitle')} subtitle={t('admin.resourcesSubtitle')} />
      {!rows ? <Loading /> : (
        <div className="card table-card">
          <table className="table">
            <thead><tr><th>{t('case.resource')}</th><th>{t('common.category')}</th><th>{t('admin.contact')}</th><th>{t('admin.visible')}</th><th>{t('common.status')}</th><th /></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} className={r.active ? '' : 'row-muted'}>
                  <td><strong>{resName(r)}</strong><div className="tiny muted">{t(`resourceTypes.${r.type}`)}</div></td>
                  <td className="small">{t(`categories.${r.category}`)}</td>
                  <td className="small">{r.contact}</td>
                  <td>{r.student_visible ? t('common.yes') : t('common.no')}</td>
                  <td>{r.active ? t('admin.active') : t('admin.inactive')}</td>
                  <td><button type="button" className="ghost small" onClick={() => toggle(r)}>{r.active ? t('admin.disable') : t('admin.enable')}</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}

export function Audit() {
  const { t, fmtDateTime } = useI18n()
  const [rows, setRows] = useState(null)
  useEffect(() => { api('/admin/audit?limit=200').then(setRows) }, [])
  return (
    <>
      <PageHeader title={t('admin.auditTitle')} subtitle={t('admin.auditSubtitle')} />
      {!rows ? <Loading /> : (
        <div className="card table-card">
          <table className="table compact">
            <thead><tr><th>{t('admin.when')}</th><th>{t('admin.actor')}</th><th>{t('admin.action')}</th><th>{t('admin.entity')}</th></tr></thead>
            <tbody>
              {rows.map((a) => (
                <tr key={a.id}>
                  <td className="small">{fmtDateTime(a.created_at)}</td>
                  <td>{a.actor ? `${a.actor.name} · ${t(`roles.${a.actor.role}`)}` : '—'}</td>
                  <td><code>{a.action}</code></td>
                  <td className="small">{a.entity} {a.entity_id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}

export function DemoData() {
  const { t, lang } = useI18n()
  const [language, setLanguage] = useState(lang)
  const [busy, setBusy] = useState(false)
  const [done, setDone] = useState(null)
  const [error, setError] = useState(null)

  const reset = async () => {
    if (!window.confirm(t('admin.confirm'))) return
    setBusy(true); setDone(null); setError(null)
    try { setDone(await api('/admin/reset-demo', { method: 'POST', body: { language } })) } catch (e) { setError(e) } finally { setBusy(false) }
  }

  return (
    <>
      <PageHeader title={t('admin.demoTitle')} subtitle={t('admin.demoSubtitle')} />
      <section className="card narrow">
        <fieldset className="field">
          <legend>{t('admin.demoLanguage')}</legend>
          <div className="radio-row">
            {['fr', 'en'].map((l) => (
              <label key={l} className="radio">
                <input type="radio" name="seed-lang" value={l} checked={language === l} onChange={() => setLanguage(l)} />
                {t(`lang.${l}`)}
              </label>
            ))}
          </div>
        </fieldset>
        <ErrorNote error={error} />
        {done && <p className="success" role="status">{t('admin.resetDone', { lang: t(`lang.${done.language}`), cases: done.cases })}</p>}
        <button type="button" className="primary" onClick={reset} disabled={busy}>{busy ? t('admin.resetting') : t('admin.reset')}</button>
      </section>
    </>
  )
}
