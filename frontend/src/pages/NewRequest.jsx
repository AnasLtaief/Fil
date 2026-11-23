import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import HelpPanel from '../components/HelpPanel.jsx'
import { ErrorNote, Field, PageHeader } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

const CATEGORIES = ['academic', 'attendance', 'study_methods', 'wellbeing', 'administrative', 'orientation']
const empty = { category: '', description: '', urgency: 'low', consent: false }

// The student's request form. After sending, the student lands on the home page, which shows what happens next.
export default function NewRequest() {
  const { t } = useI18n()
  const navigate = useNavigate()
  const [meta, setMeta] = useState(null)
  const [form, setForm] = useState(empty)
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => { api('/meta').then(setMeta) }, [])

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true); setError(null)
    try {
      const res = await api('/requests', { method: 'POST', body: form })
      navigate('/home', { state: { sent: res.reference } })
    } catch (err) { setError(err); setBusy(false) }
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })

  return (
    <>
      <PageHeader title={t('student.newRequest')} subtitle={t('student.subtitle')} />
      <div className="two-col">
        <section className="card">
          <form onSubmit={submit}>
            <fieldset className="field">
              <legend>{t('student.category')}</legend>
              <div className="choice-grid">
                {CATEGORIES.map((c) => (
                  <label key={c} className={`choice ${form.category === c ? 'selected' : ''}`}>
                    <input type="radio" name="category" value={c} checked={form.category === c}
                      onChange={set('category')} required />
                    <strong>{t(`categories.${c}`)}</strong>
                    <span className="muted small">{t(`student.catHint.${c}`)}</span>
                  </label>
                ))}
              </div>
            </fieldset>
            <Field label={t('student.description')} hint={t('student.descriptionHint')} htmlFor="desc">
              <textarea id="desc" rows={4} minLength={10} value={form.description} onChange={set('description')} required />
            </Field>
            <p className="hint warning-hint">{t('student.healthWarning')}</p>
            <fieldset className="field">
              <legend>{t('student.urgency')}</legend>
              <div className="segmented">
                {['low', 'medium', 'high'].map((u) => (
                  <label key={u} className={`seg seg-${u} ${form.urgency === u ? 'selected' : ''}`}>
                    <input type="radio" name="urgency" value={u} checked={form.urgency === u} onChange={set('urgency')} />
                    <strong>{t(`urgency.${u}`)}</strong>
                    <span className="small">{t(`student.urgencyHint.${u}`)}</span>
                  </label>
                ))}
              </div>
            </fieldset>
            <div className="consent">
              <h3>{t('student.consentTitle')}</h3>
              <ul>
                <li>{t('student.consentWhat')}</li>
                <li>{t('student.consentWho')}</li>
                <li>{t('student.consentHow', { days: meta?.retention_days ?? 365 })}</li>
                <li>{t('student.consentRights')}</li>
              </ul>
              <label className="checkbox">
                <input type="checkbox" checked={form.consent} onChange={set('consent')} />
                <span>{t('student.consentBox')}</span>
              </label>
            </div>
            <ErrorNote error={error} />
            <button className="primary" type="submit" disabled={busy || !form.consent}>{t('student.send')}</button>
          </form>
        </section>
        <HelpPanel highlight={form.category === 'wellbeing'} />
      </div>
    </>
  )
}
