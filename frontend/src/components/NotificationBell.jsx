import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { useI18n } from '../i18n/index.jsx'

function BellIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M6 9a6 6 0 0 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9z" />
      <path d="M10 20a2 2 0 0 0 4 0" />
    </svg>
  )
}

// In-app notifications: short pointers ("New case SUP-0031 to review"), never case content.
export default function NotificationBell() {
  const { t, fmtDate, fmtDateTime } = useI18n()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [data, setData] = useState({ unread: 0, items: [] })
  const [open, setOpen] = useState(false)
  const [fresh, setFresh] = useState(new Set())
  const box = useRef(null)

  const load = useCallback(() => api('/notifications').then(setData).catch(() => {}), [])
  useEffect(() => {
    load()
    const id = setInterval(load, 30000)
    return () => clearInterval(id)
  }, [load])

  useEffect(() => {
    if (!open) return undefined
    const onDown = (e) => { if (box.current && !box.current.contains(e.target)) setOpen(false) }
    const onKey = (e) => { if (e.key === 'Escape') setOpen(false) }
    document.addEventListener('mousedown', onDown)
    document.addEventListener('keydown', onKey)
    return () => { document.removeEventListener('mousedown', onDown); document.removeEventListener('keydown', onKey) }
  }, [open])

  const toggle = async () => {
    if (open) { setOpen(false); return }
    const res = await api('/notifications').catch(() => data)
    setFresh(new Set(res.items.filter((n) => !n.read).map((n) => n.id)))
    setData(res)
    setOpen(true)
    if (res.unread > 0) {
      api('/notifications/read', { method: 'POST' }).then(() =>
        setData((d) => ({ unread: 0, items: d.items.map((n) => ({ ...n, read: true })) }))).catch(() => {})
    }
  }

  const text = (n) => {
    const p = n.payload || {}
    return t(`notif.${n.type}`, {
      reference: p.reference, date: fmtDate(p.date), due_date: fmtDate(p.due_date), rating: p.rating,
      status: p.status ? t(`statuses.${p.status}`) : '',
    })
  }
  const canOpen = (n) => user.role === 'advisor' && n.case_id
  const go = (n) => { setOpen(false); navigate(`/cases/${n.case_id}`) }

  return (
    <div className="bell" ref={box}>
      <button type="button" className="bell-button" onClick={toggle} aria-expanded={open}
        aria-label={`${t('notif.title')}${data.unread ? ` (${t('notif.unread', { n: data.unread })})` : ''}`}>
        <BellIcon />
        {data.unread > 0 && <span className="bell-count" aria-hidden="true">{data.unread > 9 ? '9+' : data.unread}</span>}
      </button>
      {open && (
        <div className="bell-panel" role="region" aria-label={t('notif.title')}>
          <div className="bell-head">
            <h2>{t('notif.title')}</h2>
            <button type="button" className="ghost small" onClick={() => setOpen(false)}>{t('notif.close')}</button>
          </div>
          {data.items.length === 0 ? <p className="muted small">{t('notif.empty')}</p> : (
            <ul>
              {data.items.map((n) => (
                <li key={n.id} className={fresh.has(n.id) ? 'fresh' : ''}>
                  {canOpen(n) ? (
                    <button type="button" className="bell-item" onClick={() => go(n)}>
                      <span>{text(n)}</span><span className="tiny muted">{fmtDateTime(n.created_at)}</span>
                    </button>
                  ) : (
                    <div className="bell-item static">
                      <span>{text(n)}</span><span className="tiny muted">{fmtDateTime(n.created_at)}</span>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  )
}
