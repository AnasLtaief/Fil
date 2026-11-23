import { useRef, useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { ErrorNote, PageHeader } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

const CHANNELS = ['email', 'phone', 'in_person']
const TIMES = ['morning', 'afternoon', 'evening', 'any']

// Personal settings. Each change is saved as soon as it is made.
export default function Settings() {
  const { t, setLang } = useI18n()
  const { user, setPreferences } = useAuth()
  const p = user.preferences
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState(null)
  const timer = useRef(null)

  const save = async (patch) => {
    setError(null)
    const before = p
    setPreferences({ ...p, ...patch })  // shown at once; the server's answer replaces it, or it is undone
    try {
      const res = await api('/me/preferences', { method: 'PATCH', body: patch })
      setPreferences(res)
      setSaved(true)
      clearTimeout(timer.current)
      timer.current = setTimeout(() => setSaved(false), 2500)
    } catch (e) { setPreferences(before); setError(e) }
  }

  const chooseLanguage = (value) => {
    if (value !== 'auto') setLang(value)
    save({ language: value === 'auto' ? null : value })
  }
  const lang = p.language || 'auto'

  return (
    <>
      <PageHeader title={t('settings.title')} subtitle={t('settings.subtitle')}>
        <span className={`saved-note ${saved ? 'on' : ''}`} role="status" aria-live="polite">{saved ? `✓ ${t('settings.saved')}` : ''}</span>
      </PageHeader>
      <ErrorNote error={error} />
      <div className="settings-grid">
        <section className="card">
          <h2>{t('settings.display')}</h2>
          <fieldset className="field">
            <legend>{t('settings.language')}</legend>
            <div className="radio-col">
              {[['auto', t('settings.languageAuto')], ['fr', t('lang.fr')], ['en', t('lang.en')]].map(([v, label]) => (
                <label key={v} className="radio">
                  <input type="radio" name="language" checked={lang === v} onChange={() => chooseLanguage(v)} /> {label}
                </label>
              ))}
            </div>
          </fieldset>
          <fieldset className="field">
            <legend>{t('settings.textSize')}</legend>
            <div className="radio-row">
              {['normal', 'large'].map((v) => (
                <label key={v} className="radio">
                  <input type="radio" name="text_size" checked={p.text_size === v} onChange={() => save({ text_size: v })} /> {t(`settings.${v}`)}
                </label>
              ))}
            </div>
          </fieldset>
          <div className="field">
            <label className="checkbox">
              <input type="checkbox" checked={p.high_contrast} onChange={(e) => save({ high_contrast: e.target.checked })} />
              <span><strong>{t('settings.contrast')}</strong><br /><span className="muted small">{t('settings.contrastHint')}</span></span>
            </label>
          </div>
        </section>

        {user.role === 'student' && (
          <section className="card">
            <h2>{t('settings.contact')}</h2>
            <p className="muted small">{t('settings.contactHint')}</p>
            <div className="field">
              <label htmlFor="channel">{t('settings.channel')}</label>
              <select id="channel" value={p.preferred_channel || ''}
                onChange={(e) => save({ preferred_channel: e.target.value || null })}>
                <option value="">{t('settings.notSet')}</option>
                {CHANNELS.map((c) => <option key={c} value={c}>{t(`settings.channels.${c}`)}</option>)}
              </select>
            </div>
            <div className="field">
              <label htmlFor="when">{t('settings.time')}</label>
              <select id="when" value={p.preferred_time || ''}
                onChange={(e) => save({ preferred_time: e.target.value || null })}>
                <option value="">{t('settings.notSet')}</option>
                {TIMES.map((c) => <option key={c} value={c}>{t(`settings.times.${c}`)}</option>)}
              </select>
            </div>
          </section>
        )}
      </div>
    </>
  )
}
