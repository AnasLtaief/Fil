import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../api.js'
import { Category, Loading, OverdueTag, PageHeader, SensitiveTag, Status, Urgency } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

const FILTERS = ['', 'new', 'in_review', 'assessed', 'referred', 'in_follow_up', 'closed']

export default function Worklist() {
  const { t, fmtDate } = useI18n()
  const [cases, setCases] = useState(null)
  const [params] = useSearchParams()
  const [status, setStatus] = useState(FILTERS.includes(params.get('status')) ? params.get('status') : '')
  const [overdue, setOverdue] = useState(params.get('overdue') === '1')
  const [mine, setMine] = useState(params.get('mine') === '1')

  useEffect(() => {
    const q = new URLSearchParams()
    if (status) q.set('status', status)
    if (overdue) q.set('overdue', 'true')
    if (mine) q.set('mine', 'true')
    setCases(null)
    api(`/cases?${q}`).then(setCases)
  }, [status, overdue, mine])

  return (
    <>
      <PageHeader title={t('worklist.title')} subtitle={t('worklist.subtitle')} />
      <div className="filters" role="group">
        <div className="chips">
          {FILTERS.map((s) => (
            <button key={s || 'all'} type="button" className={`chip ${status === s ? 'active' : ''}`}
              aria-pressed={status === s} onClick={() => setStatus(s)}>
              {s ? t(`statuses.${s}`) : t('worklist.all')}
            </button>
          ))}
        </div>
        <label className="checkbox"><input type="checkbox" checked={overdue} onChange={(e) => setOverdue(e.target.checked)} /> {t('worklist.overdueOnly')}</label>
        <label className="checkbox"><input type="checkbox" checked={mine} onChange={(e) => setMine(e.target.checked)} /> {t('worklist.mine')}</label>
      </div>

      {cases === null ? <Loading /> : cases.length === 0 ? <p className="muted">{t('worklist.empty')}</p> : (
        <div className="card table-card">
          <p className="small muted table-count">{t('worklist.count', { n: cases.length })}</p>
          <table className="table">
            <thead>
              <tr>
                <th>{t('common.reference')}</th><th>{t('common.student')}</th><th>{t('common.category')}</th>
                <th>{t('common.urgency')}</th><th>{t('common.status')}</th><th>{t('common.owner')}</th>
                <th>{t('common.nextReview')}</th><th>{t('common.created')}</th>
              </tr>
            </thead>
            <tbody>
              {cases.map((c) => (
                <tr key={c.id} className={c.overdue ? 'row-overdue' : ''}>
                  <td><Link to={`/cases/${c.id}`} className="ref-link">{c.reference}</Link></td>
                  <td>{c.student.full_name}</td>
                  <td><Category value={c.category} /> {c.sensitive && <SensitiveTag />}</td>
                  <td><Urgency value={c.urgency} /></td>
                  <td><Status value={c.status} /></td>
                  <td>{c.owner?.name || <span className="muted">{t('common.unassigned')}</span>}</td>
                  <td>{c.status === 'in_follow_up' && c.next_review_date ? fmtDate(c.next_review_date) : '—'} {c.overdue && <OverdueTag />}</td>
                  <td>{fmtDate(c.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}
