import { useI18n } from '../i18n/index.jsx'

// Turns each stored event into a sentence in the current language.
export default function Timeline({ events }) {
  const { t, fmtDate, fmtDateTime, lang } = useI18n()

  const sentence = (e) => {
    const p = e.payload || {}
    switch (e.type) {
      case 'created': return t('events.created', { source: t(`sources.${p.source}`) })
      case 'suggestion_generated':
        return p.manual_review ? t('events.suggestion_manual')
          : t('events.suggestion_generated', { category: t(`categories.${p.category}`), urgency: t(`urgency.${p.urgency}`) })
      case 'decision_recorded': return t('events.decision_recorded', { verdict: t(`verdicts.${p.verdict}`) })
      case 'status_changed': return t('events.status_changed', { from: t(`statuses.${p.from}`), to: t(`statuses.${p.to}`) })
      case 'assessed': return t('events.assessed', { category: t(`categories.${p.category}`), urgency: t(`urgency.${p.urgency}`) })
      case 'referred': return t('events.referred', { resource: lang === 'fr' ? p.resource_fr : p.resource_en })
      case 'action_created': return t('events.action_created', { owner: p.owner, description: p.description, date: fmtDate(p.due_date) })
      case 'action_completed': return t('events.action_completed', { description: p.description })
      case 'action_reopened': return t('events.action_reopened', { description: p.description })
      case 'review_scheduled': return t('events.review_scheduled', { date: fmtDate(p.date) })
      case 'outcome_recorded': return t('events.outcome_recorded', { result: t(`outcomes.${p.result}`) })
      case 'reopened': return t('events.reopened')
      case 'reassigned': return p.from ? t('events.reassigned', { from: p.from, to: p.to }) : t('events.assigned', { to: p.to })
      case 'feedback_received': return t('events.feedback_received', { rating: p.rating })
      default: return e.type
    }
  }

  const detail = (e) => e.payload?.reason || e.payload?.comment || e.payload?.note || null

  return (
    <ol className="timeline">
      {events.map((e) => (
        <li key={e.id} className={`ev ev-${e.type}`}>
          <div className="ev-text">{sentence(e)}</div>
          {detail(e) && <div className="ev-detail">“{detail(e)}”</div>}
          <div className="ev-meta">{e.actor ? e.actor.name : t('events.system')} · {fmtDateTime(e.created_at)}</div>
        </li>
      ))}
    </ol>
  )
}
