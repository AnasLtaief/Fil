import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import { homeFor, useAuth } from '../auth.jsx'
import { Logo } from '../components/Layout.jsx'
import { ErrorNote, Field, LanguageSwitch } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

export default function Login() {
  const { t } = useI18n()
  const { login } = useAuth()
  const navigate = useNavigate()
  const [meta, setMeta] = useState(null)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => { api('/meta').then(setMeta).catch(() => {}) }, [])

  const signIn = async (e, p) => {
    setBusy(true)
    setError(null)
    try {
      const user = await login(e, p)
      navigate(homeFor(user.role))
    } catch (err) {
      setError(err)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="login-page">
      <div className="login-top"><LanguageSwitch /></div>
      <div className="login-grid">
        <section className="login-brand">
          <svg className="brand-thread" viewBox="0 0 400 300" preserveAspectRatio="none" aria-hidden="true">
            <path d="M-10 260 C 80 250, 120 170, 200 160 S 330 90, 420 40" fill="none" stroke="currentColor" strokeWidth="2" />
          </svg>
          <Logo light size={64} />
          <h1>{t('app.tagline')}</h1>
          <p className="lead">{t('login.pitch')}</p>
          <div className="brand-middle">
            <p className="brand-flow-title">{t('login.flowTitle')}</p>
            <ol className="brand-flow">
              {[1, 2, 3, 4].map((n) => <li key={n}><span>{n}</span>{t(`login.flow${n}`)}</li>)}
            </ol>
          </div>
          <div className="brand-pills">
            {[1, 2, 3].map((n) => <span key={n}>{t(`login.pill${n}`)}</span>)}
          </div>
        </section>

        <section className="card login-card">
          <h2>{t('login.title')}</h2>
          <form onSubmit={(ev) => { ev.preventDefault(); signIn(email, password) }}>
            <Field label={t('login.email')} htmlFor="email">
              <input id="email" type="email" autoComplete="username" value={email}
                onChange={(e) => setEmail(e.target.value)} required />
            </Field>
            <Field label={t('login.password')} htmlFor="password">
              <input id="password" type="password" autoComplete="current-password" value={password}
                onChange={(e) => setPassword(e.target.value)} required />
            </Field>
            <ErrorNote error={error} />
            <button type="submit" className="primary" disabled={busy}>{t('login.submit')}</button>
          </form>
          {meta?.demo_mode && (
            <>
              <hr />
              <h2>{t('login.demoTitle')}</h2>
              <p className="muted">{t('login.demoHint')}</p>
              <div className="demo-accounts">
                {meta.demo_accounts.map((a) => (
                  <button key={a.email} type="button" className="demo-account" disabled={busy}
                    onClick={() => signIn(a.email, meta.demo_password)}>
                    <span className={`role-dot role-${a.role}`} aria-hidden="true" />
                    <span>
                      <strong>{t(`login.accounts.${a.label}`)}</strong>
                      <span className="muted small">{t(`login.accountHints.${a.label}`)}</span>
                    </span>
                  </button>
                ))}
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  )
}
