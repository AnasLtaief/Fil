import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api.js'
import { Category, ErrorNote, Loading, PageHeader, SensitiveTag, Status, Urgency } from '../components/ui.jsx'
import { classLabel } from '../components/StudentPicker.jsx'
import { useI18n } from '../i18n/index.jsx'

export default function StudentFile() {
  const { id } = useParams()
  const { t, fmtDate } = useI18n()
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => { api(`/students/${id}`).then(setData).catch(setError) }, [id])
  if (error) return <ErrorNote error={error} />
  if (!data) return <Loading />
  const s = data.student

  return (
    <>
      <PageHeader title={t('studentFile.title', { p: s.full_name })}
        subtitle={classLabel(t, s)} />
      <div className="two-col">
        <section className="card">
          <h2>{t('case.indicators')}</h2>
          <p className="small contact-line">
            {data.contact.channel
              ? <>{t('case.contact')}: <strong>{t(`settings.channels.${data.contact.channel}`)}</strong>
                {data.contact.time && <> · {t(`settings.times.${data.contact.time}`)}</>}</>
              : <span className="muted">{t('case.contactNone')}</span>}
          </p>
          <dl className="indicators">
            <div><dt>{t('fields.absences_30d')}</dt><dd>{s.absences_30d}</dd></div>
            <div><dt>{t('fields.grade_change')}</dt><dd>{s.grade_change > 0 ? `+${s.grade_change}` : s.grade_change}</dd></div>
            <div><dt>{t('fields.missed_deadlines')}</dt><dd>{s.missed_deadlines}</dd></div>
          </dl>
        </section>
        <section className="card">
          <h2>{t('studentFile.cases')}</h2>
          <ul className="request-list">
            {data.cases.map((c) => (
              <li key={c.id}>
                <div className="request-head">
                  <Link to={`/cases/${c.id}`} className="ref-link">{c.reference}</Link>
                  <span className="muted small">{fmtDate(c.created_at)}</span>
                </div>
                <div><Category value={c.category} /> {c.sensitive && <SensitiveTag />}</div>
                <div><Status value={c.status} /> <Urgency value={c.urgency} /></div>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </>
  )
}
