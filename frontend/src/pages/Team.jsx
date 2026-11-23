import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { Category, Loading, PageHeader, Status, Urgency } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

// Open cases per advisor. Counts only cover cases the viewer may see (sensitive ones stay hidden).
export default function Team() {
  const { t } = useI18n()
  const [data, setData] = useState(null)
  useEffect(() => { api('/workload').then(setData) }, [])
  if (!data) return <Loading />
  const max = Math.max(1, ...data.advisors.map((a) => a.open_cases))

  return (
    <>
      <PageHeader title={t('team.title')} subtitle={t('team.subtitle')} />
      <div className="card table-card">
        <table className="table">
          <thead>
            <tr>
              <th>{t('team.advisor')}</th><th>{t('team.open')}</th><th>{t('team.high')}</th>
              <th>{t('team.overdue')}</th><th>{t('team.reviews')}</th><th>{t('team.actions')}</th>
            </tr>
          </thead>
          <tbody>
            {data.advisors.map((a) => (
              <tr key={a.advisor.id}>
                <td>
                  <strong>{a.advisor.name}</strong> {a.is_me && <span className="badge">{t('team.you')}</span>}
                  {a.advisor.can_view_sensitive && <div className="tiny muted"><span aria-hidden="true">🔒</span> {t('team.sensitive')}</div>}
                </td>
                <td>
                  <div className="load">
                    <span className="load-track"><span className="load-fill" style={{ width: `${(100 * a.open_cases) / max}%` }} /></span>
                    <strong>{a.open_cases}</strong>
                  </div>
                </td>
                <td>{a.high_urgency}</td>
                <td>{a.overdue > 0 ? <span className="badge overdue"><span aria-hidden="true">⏰</span> {a.overdue}</span> : '0'}</td>
                <td>{a.reviews_this_week}</td>
                <td>{a.open_actions}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="muted small scope-note">{t('team.scope')}</p>

      <section className="card">
        <h2>{t('team.unassigned')}</h2>
        {data.unassigned.length === 0 ? <p className="muted">{t('team.noUnassigned')}</p> : (
          <table className="table compact">
            <tbody>
              {data.unassigned.map((c) => (
                <tr key={c.id}>
                  <td><Link to={`/cases/${c.id}`} className="ref-link">{c.reference}</Link></td>
                  <td><Category value={c.category} /></td>
                  <td><Urgency value={c.urgency} /></td>
                  <td><Status value={c.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  )
}
