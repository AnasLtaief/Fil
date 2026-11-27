import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { useI18n } from '../i18n/index.jsx'
import NotificationBell from './NotificationBell.jsx'
import { LanguageSwitch } from './ui.jsx'

const NAV = {
  student: [['/home', 'nav.home'], ['/request/new', 'nav.newRequest']],
  teacher: [['/home', 'nav.home'], ['/concern/new', 'nav.concern']],
  advisor: [['/home', 'nav.home'], ['/cases', 'nav.worklist'], ['/team', 'nav.team'], ['/dashboard', 'nav.dashboard']],
  admin: [['/home', 'nav.home'], ['/dashboard', 'nav.dashboard'], ['/admin/rules', 'nav.rules'],
    ['/admin/resources', 'nav.resources'], ['/admin/audit', 'nav.audit'], ['/admin/pilot', 'nav.pilot'],
    ['/admin/demo', 'nav.demo']],
}

// Fil mark: a signal (dot) carried by one continuous thread that ends in a leaf (growth, outcome).
export function Mark({ size = 30, light = false }) {
  return (
    <svg viewBox="0 0 40 40" width={size} height={size} aria-hidden="true" className="mark">
      <rect width="40" height="40" rx="11" fill={light ? '#ffffff' : 'var(--brand)'} />
      <path d="M8.5 31c6 0 7-7.5 11.5-9" fill="none" stroke={light ? 'var(--brand)' : '#ffffff'} strokeWidth="2.6" strokeLinecap="round" />
      <circle cx="8.5" cy="31" r="2.6" fill={light ? 'var(--brand)' : '#ffffff'} />
      <path d="M20 22c0-8 5-13 12.5-14 0 8-5 13-12.5 14z" fill="var(--sprout)" />
      <path d="M20.5 21.5 29.5 11" fill="none" stroke={light ? 'var(--brand)' : 'var(--brand-dark)'} strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  )
}

export function Logo({ light = false, size = 30 }) {
  const { t } = useI18n()
  return (
    <span className={`logo ${light ? 'light' : ''}`}>
      <Mark size={size} light={light} />
      <span className="logo-text">{t('app.name')}</span>
    </span>
  )
}

export default function Layout() {
  const { user, logout } = useAuth()
  const { t } = useI18n()
  const navigate = useNavigate()

  return (
    <div className="shell">
      <header className="topbar">
        <Logo />
        <nav aria-label="Main">
          {(NAV[user.role] || []).map(([to, key]) => (
            <NavLink key={to} to={to} className={({ isActive }) => (isActive ? 'active' : '')}>{t(key)}</NavLink>
          ))}
        </nav>
        <div className="topbar-right">
          <LanguageSwitch />
          <NotificationBell />
          <NavLink to="/settings" className={({ isActive }) => `settings-link ${isActive ? 'active' : ''}`}>
            <span className="who">
              <strong>{user.name}</strong>
              <span className="muted">{t(`roles.${user.role}`)} · {t('nav.settings')}</span>
            </span>
          </NavLink>
          <button type="button" className="ghost" onClick={() => { logout(); navigate('/login') }}>{t('nav.logout')}</button>
        </div>
      </header>
      <main className="content"><Outlet /></main>
    </div>
  )
}
