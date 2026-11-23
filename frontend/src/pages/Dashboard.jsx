import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { Loading, PageHeader, Tile } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

// One measure across items: a single-hue horizontal bar chart. Hidden groups show "<n" with no bar.
function Bars({ title, data, labelOf, min }) {
  const { t } = useI18n()
  const max = Math.max(1, ...Object.values(data).map((d) => d.count || 0))
  const entries = Object.entries(data).filter(([, d]) => d.hidden || d.count > 0)
  return (
    <section className="card">
      <h2>{title}</h2>
      <ul className="bars">
        {entries.map(([key, d]) => {
          const label = labelOf(key)
          const value = d.hidden ? t('common.hidden', { n: min }) : d.count
          return (
            <li key={key} title={`${label}: ${value}`}>
              <span className="bar-label">{label}</span>
              <span className="bar-track">
                {d.hidden
                  ? <span className="bar-hidden" />
                  : <span className="bar-fill" style={{ width: `${(100 * d.count) / max}%` }} />}
              </span>
              <span className={`bar-value ${d.hidden ? 'muted' : ''}`}>{value}</span>
            </li>
          )
        })}
      </ul>
    </section>
  )
}

export default function Dashboard() {
  const { t } = useI18n()
  const [d, setD] = useState(null)
  useEffect(() => { api('/dashboard').then(setD) }, [])
  if (!d) return <Loading />
  const min = d.min_group_size
  const pct = (s) => (s.hidden ? t('common.hidden', { n: min }) : `${s.value}%`)
  const days = (v) => (v == null ? t('common.hidden', { n: min }) : t('dashboard.days', { n: v }))

  return (
    <>
      <PageHeader title={t('dashboard.title')} subtitle={t('dashboard.subtitle')} />
      <div className="tiles">
        <Tile label={t('dashboard.total')} value={d.total_cases} />
        <Tile label={t('dashboard.open')} value={d.open_cases} />
        <Tile label={t('dashboard.withNext')} value={pct(d.with_owner_and_next_step)}
          sub={d.with_owner_and_next_step.base ? t('dashboard.of', { n: d.with_owner_and_next_step.base }) : null} />
        <Tile label={t('dashboard.overdue')} value={pct(d.overdue_follow_up)}
          sub={d.overdue_follow_up.base ? t('dashboard.of', { n: d.overdue_follow_up.base }) : t('dashboard.notEnough')} />
        <Tile label={t('dashboard.toDecision')} value={days(d.median_days_to_decision)} />
        <Tile label={t('dashboard.toClose')} value={days(d.median_days_to_closure)} />
        <Tile label={t('dashboard.feedbackAvg')}
          value={d.feedback.hidden ? t('common.hidden', { n: min }) : `${d.feedback.average} ★`}
          sub={d.feedback.hidden ? t('dashboard.notEnough') : t('dashboard.feedbackCount', { n: d.feedback.count })} />
      </div>
      <div className="two-col even">
        <Bars title={t('dashboard.byCategory')} data={d.by_category} min={min} labelOf={(k) => t(`categories.${k}`)} />
        <Bars title={t('dashboard.byStatus')} data={d.by_status} min={min} labelOf={(k) => t(`statuses.${k}`)} />
      </div>
      <p className="privacy-note"><span aria-hidden="true">🔒</span> {t('dashboard.privacy', { n: min })}</p>
    </>
  )
}
