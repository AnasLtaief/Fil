import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { api } from '../api.js'
import { Loading, OverdueTag, PageHeader, Status, Tile, greetingKey, firstName } from '../components/ui.jsx'
import { useAuth } from '../auth.jsx'
import { useI18n } from '../i18n/index.jsx'

export function MyActions({ actions, reload }) {
  const { t, fmtDate } = useI18n()
  const [comments, setComments] = useState({})
  if (actions === null) return <Loading />
  if (actions.length === 0) return <p className="muted">{t('teacher.noActions')}</p>

  const update = async (a, status) => {
    await api(`/actions/${a.id}`, { method: 'PATCH', body: { status, comment: comments[a.id] || null } })
    reload()
  }
  return (
    <ul className="action-list">
      {actions.map((a) => (
        <li key={a.id} className={a.status === 'done' ? 'done' : ''}>
          <div>
            <strong>{a.description}</strong>
            <div className="small muted">
              {t('teacher.case')} {a.case_reference} · {t('common.due', { date: fmtDate(a.due_date) })}
              {a.overdue && <> <OverdueTag /></>}
            </div>
            {a.comment && <div className="small">“{a.comment}”</div>}
          </div>
          {a.status === 'open' ? (
            <div className="inline-form">
              <input aria-label={t('common.comment')} placeholder={t('teacher.commentPlaceholder')}
                value={comments[a.id] || ''} onChange={(e) => setComments({ ...comments, [a.id]: e.target.value })} />
              <button type="button" onClick={() => update(a, 'done')}>{t('teacher.markDone')}</button>
            </div>
          ) : (
            <button type="button" className="ghost small" onClick={() => update(a, 'open')}>{t('teacher.reopen')}</button>
          )}
        </li>
      ))}
    </ul>
  )
}


export default function TeacherHome() {
  const { t, fmtDate } = useI18n()
  const { user } = useAuth()
  const location = useLocation()
  const [home, setHome] = useState(null)
  const [concerns, setConcerns] = useState(null)
  const [actions, setActions] = useState(null)

  const loadHome = () => api('/home').then(setHome)
  const loadActions = () => { api('/actions/mine').then(setActions); loadHome() }
  useEffect(() => { loadHome(); api('/concerns/mine').then(setConcerns); api('/actions/mine').then(setActions) }, [])

  const sent = location.state?.sent
  const next = home?.next_action
  return (
    <>
      <PageHeader title={t(`home.greeting.${greetingKey()}`, { name: firstName(user.name) })} subtitle={t('home.teacher.subtitle')}>
        <Link to="/concern/new" className="btn primary">{t('home.teacher.report')}</Link>
      </PageHeader>
      {sent && <p className="success" role="status">{t('teacher.sent', { ref: sent })}</p>}
      {home === null ? <Loading /> : (
        <div className="tiles">
          <Tile label={t('home.teacher.concernsOpen')} value={home.concerns_open} />
          <Tile label={t('home.teacher.actionsOpen')} value={home.actions_open} />
          <Tile label={t('home.teacher.actionsOverdue')} value={home.actions_overdue} tone={home.actions_overdue ? 'alert' : null} />
        </div>
      )}
      <div className="two-col">
        <div className="stack">
          <section className="card next-step">
            <h2>{t('home.teacher.nextAction')}</h2>
            {next ? (
              <>
                <p className="next-text">{next.description}</p>
                <p className="small muted">{t('teacher.case')} {next.case_reference} · {t('common.due', { date: fmtDate(next.due_date) })} {next.overdue && <OverdueTag />}</p>
              </>
            ) : <p className="muted">{t('home.teacher.none')}</p>}
          </section>
          <section className="card">
            <h2>{t('teacher.myActions')}</h2>
            <MyActions actions={actions} reload={loadActions} />
          </section>
        </div>
        <section className="card">
          <h2>{t('teacher.myConcerns')}</h2>
          <p className="muted small">{t('teacher.concernsHint')}</p>
          {concerns === null ? <Loading /> : concerns.length === 0 ? <p className="muted">{t('teacher.noConcerns')}</p> : (
            <table className="table compact">
              <thead><tr><th>{t('common.reference')}</th><th>{t('common.student')}</th><th>{t('common.created')}</th><th>{t('common.status')}</th></tr></thead>
              <tbody>
                {concerns.map((c) => (
                  <tr key={c.reference}><td>{c.reference}</td><td>{c.student}</td><td>{fmtDate(c.created_at)}</td><td><Status value={c.status} /></td></tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </div>
    </>
  )
}
