import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { useI18n } from '../i18n/index.jsx'

// Urgency is shown with an icon AND a word, never by colour alone.
const URGENCY_ICON = { high: '▲', medium: '◆', low: '○' }

export function Urgency({ value }) {
  const { t } = useI18n()
  if (!value) return null
  return (
    <span className={`badge urgency-${value}`}>
      <span aria-hidden="true">{URGENCY_ICON[value]}</span> {t(`urgency.${value}`)}
    </span>
  )
}

export function Status({ value }) {
  const { t } = useI18n()
  return <span className={`badge status status-${value}`}>{t(`statuses.${value}`)}</span>
}

export function Category({ value }) {
  const { t } = useI18n()
  return <span>{t(`categories.${value || 'unassigned'}`)}</span>
}

export function SensitiveTag() {
  const { t } = useI18n()
  return <span className="badge sensitive"><span aria-hidden="true">🔒</span> {t('common.sensitive')}</span>
}

export function OverdueTag() {
  const { t } = useI18n()
  return <span className="badge overdue"><span aria-hidden="true">⏰</span> {t('common.overdue')}</span>
}

export function ErrorNote({ error }) {
  const { t } = useI18n()
  if (!error) return null
  const key = `errors.${error.code}`
  const text = t(key)
  return <p className="error" role="alert">{text === key ? t('common.error') : text}</p>
}

export function PageHeader({ title, subtitle, children }) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="muted">{subtitle}</p>}
      </div>
      {children && <div className="page-actions">{children}</div>}
    </div>
  )
}

export function Field({ label, hint, children, htmlFor }) {
  return (
    <div className="field">
      <label htmlFor={htmlFor}>{label}</label>
      {children}
      {hint && <p className="hint">{hint}</p>}
    </div>
  )
}

export function Loading() {
  const { t } = useI18n()
  return <p className="muted" aria-live="polite">{t('common.loading')}</p>
}

export function LanguageSwitch() {
  const { lang, setLang, t } = useI18n()
  const { user, setPreferences } = useAuth()
  const choose = (l) => {
    setLang(l)
    // When signed in, the choice is saved to the profile so it follows the person to any device.
    if (user) {
      setPreferences({ ...user.preferences, language: l })
      api('/me/preferences', { method: 'PATCH', body: { language: l } }).then(setPreferences).catch(() => {})
    }
  }
  return (
    <div className="lang-switch" role="group" aria-label={t('lang.label')}>
      {['fr', 'en'].map((l) => (
        <button key={l} type="button" className={lang === l ? 'active' : ''} aria-pressed={lang === l}
          onClick={() => choose(l)} lang={l}>
          {l.toUpperCase()}
        </button>
      ))}
    </div>
  )
}

// A number with a label. With `to` it becomes a link to the matching list.
export function Tile({ label, value, sub, to, tone }) {
  const body = (
    <>
      <div className="tile-value">{value}</div>
      <div className="tile-label">{label}</div>
      {sub && <div className="tile-sub">{sub}</div>}
    </>
  )
  const cls = `tile ${to ? 'tile-link' : ''} ${tone ? `tile-${tone}` : ''}`
  return to ? <Link to={to} className={cls}>{body}</Link> : <div className={cls}>{body}</div>
}

// First word of a full name: greetings use the first name, like a person would.
export const firstName = (name = '') => name.trim().split(/\s+/)[0]

// "Good morning, Name": the greeting follows the time of day.
export function greetingKey(date = new Date()) {
  const h = date.getHours()
  return h < 12 ? 'morning' : h < 18 ? 'afternoon' : 'evening'
}

// Filled and empty stars: the shape carries the value, not only the colour.
export function Stars({ value }) {
  const { t } = useI18n()
  return (
    <span className="stars-static" role="img" aria-label={t('feedback.stars', { n: value })}>
      {[1, 2, 3, 4, 5].map((n) => <span key={n} aria-hidden="true">{n <= value ? '★' : '☆'}</span>)}
    </span>
  )
}
