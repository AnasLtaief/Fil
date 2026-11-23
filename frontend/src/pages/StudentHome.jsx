import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { api } from '../api.js'
import FeedbackForm from '../components/FeedbackForm.jsx'
import HelpPanel from '../components/HelpPanel.jsx'
import { Loading, PageHeader, Stars, greetingKey, firstName } from '../components/ui.jsx'
import { useAuth } from '../auth.jsx'
import { useI18n } from '../i18n/index.jsx'

const STEPS = ['new', 'in_review', 'assessed', 'referred', 'in_follow_up', 'closed']

function ProgressDots({ status }) {
  const { t } = useI18n()
  const at = STEPS.indexOf(status)
  return (
    <ol className="progress-dots" aria-label={t(`statuses.${status}`)}>
      {STEPS.map((s, i) => <li key={s} className={i <= at ? 'done' : ''} title={t(`statuses.${s}`)} />)}
    </ol>
  )
}

// The one thing the student needs to know: what happens next, in plain words.
function NextStep({ step, reload }) {
  const { t, fmtDate } = useI18n()
  const kind = step?.kind || 'none'
  return (
    <section className={`card next-step next-${kind}`} aria-labelledby="next-title">
      <h2 id="next-title">{t('home.student.nextStep')}</h2>
      <p className="next-text">{t(`home.student.steps.${kind}`, { ref: step?.reference, date: fmtDate(step?.date) })}</p>
      {kind === 'none' && <Link to="/request/new" className="btn primary">{t('home.student.ask')}</Link>}
      {kind === 'give_feedback' && <FeedbackForm reference={step.reference} onDone={reload} />}
    </section>
  )
}

export default function StudentHome() {
  const { t, fmtDate, resName } = useI18n()
  const { user } = useAuth()
  const location = useLocation()
  const [home, setHome] = useState(null)
  const [requests, setRequests] = useState(null)
  const [resources, setResources] = useState([])

  const load = () => { api('/home').then(setHome); api('/requests/mine').then(setRequests) }
  useEffect(() => { load(); api('/resources/public').then(setResources) }, [])

  const sent = location.state?.sent
  return (
    <>
      <PageHeader title={t(`home.greeting.${greetingKey()}`, { name: firstName(user.name) })} subtitle={t('home.student.subtitle')}>
        <Link to="/request/new" className="btn primary">{t('home.student.ask')}</Link>
      </PageHeader>
      {sent && <p className="success" role="status">{t('student.sent', { ref: sent })}</p>}
      <HelpPanel className="help-mobile" />
      <div className="two-col">
        <div className="stack">
          {home === null ? <Loading /> : <NextStep step={home.next_step} reload={load} />}
          {home && !home.contact_set && (
            <section className="card contact-nudge">
              <h2>{t('home.student.contactTitle')}</h2>
              <p>{t('home.student.contactBody')}</p>
              <Link to="/settings" className="btn">{t('home.student.contactCta')}</Link>
            </section>
          )}
          <section className="card">
            <h2>{t('student.myRequests')}</h2>
            {requests === null ? <Loading /> : requests.length === 0 ? <p className="muted">{t('student.empty')}</p> : (
              <ul className="request-list">
                {requests.map((r) => (
                  <li key={r.reference}>
                    <div className="request-head">
                      <strong>{t(`categories.${r.category}`)}</strong>
                      <span className="muted small">{r.reference} · {fmtDate(r.created_at)}</span>
                    </div>
                    <ProgressDots status={r.status} />
                    <p>{t(`student.plain.${r.status}`)}
                      {r.next_review_date && <> {t('student.nextCheck', { date: fmtDate(r.next_review_date) })}</>}
                      {r.outcome && <> {t('student.outcome', { o: t(`outcomes.${r.outcome}`) })}</>}
                    </p>
                    {r.rating && <p className="small"><Stars value={r.rating} /> {t('feedback.yours', { n: r.rating })}</p>}
                    {r.status === 'closed' && !r.rating && home?.next_step?.reference !== r.reference && (
                      <FeedbackForm reference={r.reference} onDone={load} />
                    )}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>

        <div className="stack">
          <HelpPanel className="help-desktop" />
          <section className="card">
            <h2>{t('student.resources')}</h2>
            <p className="muted small">{t('student.resourcesHint')}</p>
            <ul className="resource-list">
              {resources.map((r) => (
                <li key={r.id}>
                  <strong>{resName(r)}</strong>
                  <span className="small muted">{t(`categories.${r.category}`)}</span>
                  <span className="small">{r.contact}</span>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </>
  )
}
