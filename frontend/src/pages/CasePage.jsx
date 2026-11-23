import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api.js'
import Timeline from '../components/Timeline.jsx'
import { Category, ErrorNote, Field, Loading, OverdueTag, SensitiveTag, Stars, Status, Urgency } from '../components/ui.jsx'
import WhyPanel from '../components/WhyPanel.jsx'
import { classLabel } from '../components/StudentPicker.jsx'
import { useI18n } from '../i18n/index.jsx'

const STEPS = ['new', 'in_review', 'assessed', 'referred', 'in_follow_up', 'closed']
const CATEGORIES = ['wellbeing', 'academic', 'attendance', 'study_methods', 'administrative', 'orientation']
const URGENCIES = ['low', 'medium', 'high']
const OUTCOMES = ['resolved', 'partly_resolved', 'referred_onward', 'no_response', 'withdrawn']

const inDays = (n) => { const d = new Date(); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10) }

function Stepper({ status }) {
  const { t } = useI18n()
  const at = STEPS.indexOf(status)
  return (
    <ol className="stepper" aria-label={t('common.status')}>
      {STEPS.map((s, i) => (
        <li key={s} className={i < at ? 'done' : i === at ? 'current' : ''} aria-current={i === at ? 'step' : undefined}>
          <span className="step-dot">{i < at ? '✓' : i + 1}</span>
          <span className="step-label">{t(`case.steps.${s}`)}</span>
        </li>
      ))}
    </ol>
  )
}

function CategoryUrgency({ category, urgency, onChange }) {
  const { t } = useI18n()
  return (
    <div className="indicator-grid two">
      <Field label={t('common.category')} htmlFor="cu-cat">
        <select id="cu-cat" value={category || ''} onChange={(e) => onChange({ category: e.target.value, urgency })} required>
          <option value="" disabled>—</option>
          {CATEGORIES.map((c) => <option key={c} value={c}>{t(`categories.${c}`)}</option>)}
        </select>
      </Field>
      <Field label={t('common.urgency')} htmlFor="cu-urg">
        <select id="cu-urg" value={urgency || ''} onChange={(e) => onChange({ category, urgency: e.target.value })} required>
          {URGENCIES.map((u) => <option key={u} value={u}>{t(`urgency.${u}`)}</option>)}
        </select>
      </Field>
    </div>
  )
}

function ActionRows({ rows, setRows, staff }) {
  const { t } = useI18n()
  const update = (i, k, v) => setRows(rows.map((r, j) => (j === i ? { ...r, [k]: v } : r)))
  return (
    <div className="action-rows">
      {rows.map((r, i) => (
        <div key={i} className="action-row">
          <input aria-label={t('case.actionDesc')} placeholder={t('case.actionDesc')} value={r.description}
            onChange={(e) => update(i, 'description', e.target.value)} />
          <select aria-label={t('case.actionOwner')} value={r.owner_id} onChange={(e) => update(i, 'owner_id', e.target.value)}>
            <option value="" disabled>{t('case.actionOwner')}</option>
            {staff.map((s) => <option key={s.id} value={s.id}>{s.name} · {t(`roles.${s.role}`)}</option>)}
          </select>
          <input type="date" aria-label={t('case.actionDue')} value={r.due_date} onChange={(e) => update(i, 'due_date', e.target.value)} />
        </div>
      ))}
      <button type="button" className="ghost small" onClick={() => setRows([...rows, { description: '', owner_id: '', due_date: inDays(7) }])}>
        + {t('case.addAction')}
      </button>
    </div>
  )
}

function Workflow({ c, reload }) {
  const { t, fmtDate, resName } = useI18n()
  const [mode, setMode] = useState(null)
  const [form, setForm] = useState({})
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)
  const [resources, setResources] = useState([])
  const [staff, setStaff] = useState([])
  const [rows, setRows] = useState([])

  useEffect(() => {
    setMode(null); setError(null)
    setForm({ category: c.category, urgency: c.urgency, review: c.next_review_date || inDays(14) })
    setRows([{ description: '', owner_id: '', due_date: inDays(7) }])
  }, [c.status, c.category, c.urgency, c.next_review_date])
  useEffect(() => { api('/resources').then(setResources); api('/staff').then(setStaff) }, [])

  const post = async (path, body, method = 'POST') => {
    setBusy(true); setError(null)
    try { await api(`/cases/${c.id}/${path}`, { method, body }); await reload() } catch (e) { setError(e) } finally { setBusy(false) }
  }
  const cleanRows = () => rows.filter((r) => r.description.trim() && r.owner_id && r.due_date)
    .map((r) => ({ ...r, owner_id: Number(r.owner_id) }))

  if (c.status === 'new') {
    return (
      <section className="card workflow">
        <WhyPanel suggestion={c.suggestion} />
        <h3>{t('case.decide')}</h3>
        <div className="button-row">
          <button className="primary" disabled={busy || c.suggestion?.manual_review} onClick={() => post('decision', { verdict: 'accepted' })}>{t('case.accept')}</button>
          <button onClick={() => setMode('modified')} className={mode === 'modified' ? 'active' : ''}>{t('case.modify')}</button>
          <button onClick={() => setMode('rejected')} className={`danger-outline ${mode === 'rejected' ? 'active' : ''}`}>{t('case.reject')}</button>
        </div>
        {mode && (
          <form className="subform" onSubmit={(e) => { e.preventDefault(); post('decision', { verdict: mode, category: form.category, urgency: form.urgency, reason: form.reason }) }}>
            <h4>{t(mode === 'modified' ? 'case.modifyTitle' : 'case.rejectTitle')}</h4>
            {mode === 'modified' && <CategoryUrgency category={form.category} urgency={form.urgency} onChange={(v) => setForm({ ...form, ...v })} />}
            <Field label={t('common.reason')} hint={t('case.reasonHint')} htmlFor="reason">
              <textarea id="reason" rows={2} value={form.reason || ''} onChange={(e) => setForm({ ...form, reason: e.target.value })} required />
            </Field>
            <div className="button-row">
              <button className="primary" type="submit" disabled={busy}>{t('common.save')}</button>
              <button type="button" className="ghost" onClick={() => setMode(null)}>{t('common.cancel')}</button>
            </div>
          </form>
        )}
        <ErrorNote error={error} />
      </section>
    )
  }

  if (c.status === 'in_review') {
    return (
      <section className="card workflow">
        <h3>{t('case.assessTitle')}</h3>
        <p className="muted small">{t('case.assessHint')}</p>
        <form onSubmit={(e) => { e.preventDefault(); post('assessment', { notes: form.notes, category: form.category, urgency: form.urgency }) }}>
          <Field label={t('common.notes')} htmlFor="notes">
            <textarea id="notes" rows={4} value={form.notes || ''} onChange={(e) => setForm({ ...form, notes: e.target.value })} required minLength={5} />
          </Field>
          <CategoryUrgency category={form.category} urgency={form.urgency} onChange={(v) => setForm({ ...form, ...v })} />
          <ErrorNote error={error} />
          <button className="primary" type="submit" disabled={busy}>{t('common.save')}</button>
        </form>
      </section>
    )
  }

  if (c.status === 'assessed' || c.status === 'referred') {
    const followUp = (
      <form onSubmit={(e) => { e.preventDefault(); post('follow-up', { next_review_date: form.review, actions: cleanRows() }) }}>
        <h3>{t('case.followTitle')}</h3>
        <ActionRows rows={rows} setRows={setRows} staff={staff} />
        <Field label={t('case.reviewDate')} htmlFor="review">
          <input id="review" type="date" value={form.review} onChange={(e) => setForm({ ...form, review: e.target.value })} required />
        </Field>
        <ErrorNote error={error} />
        <button className="primary" type="submit" disabled={busy}>{t('case.startFollow')}</button>
      </form>
    )
    if (c.status === 'referred') return <section className="card workflow">{followUp}</section>
    const matching = resources.filter((r) => r.category === c.category)
    const others = resources.filter((r) => r.category !== c.category)
    return (
      <section className="card workflow">
        {mode !== 'skip' ? (
          <>
            <h3>{t('case.referTitle')}</h3>
            <p className="muted small">{t('case.referHint')}</p>
            <form onSubmit={(e) => { e.preventDefault(); post('referral', { resource_id: Number(form.resource_id), reason: form.reason }) }}>
              <Field label={t('case.resource')} htmlFor="res">
                <select id="res" value={form.resource_id || ''} onChange={(e) => setForm({ ...form, resource_id: e.target.value })} required>
                  <option value="" disabled>—</option>
                  <optgroup label={t(`categories.${c.category}`)}>{matching.map((r) => <option key={r.id} value={r.id}>{resName(r)}</option>)}</optgroup>
                  <optgroup label="—">{others.map((r) => <option key={r.id} value={r.id}>{resName(r)}</option>)}</optgroup>
                </select>
              </Field>
              <Field label={t('common.reason')} htmlFor="ref-reason">
                <input id="ref-reason" value={form.reason || ''} onChange={(e) => setForm({ ...form, reason: e.target.value })} required minLength={3} />
              </Field>
              <ErrorNote error={error} />
              <div className="button-row">
                <button className="primary" type="submit" disabled={busy}>{t('case.refer')}</button>
                <button type="button" className="ghost" onClick={() => { setMode('skip'); setError(null) }}>{t('case.skipReferral')}</button>
              </div>
            </form>
          </>
        ) : followUp}
      </section>
    )
  }

  if (c.status === 'in_follow_up') {
    return (
      <section className="card workflow">
        <h3>{t('case.actions')}</h3>
        <ActionList c={c} reload={reload} />
        <details className="subform">
          <summary>+ {t('case.addAction')}</summary>
          <ActionRows rows={rows} setRows={setRows} staff={staff} />
          <button type="button" disabled={busy} onClick={async () => { for (const r of cleanRows()) await post('actions', r) }}>{t('common.save')}</button>
        </details>
        <div className="review-line">
          <span>{t('common.nextReview')}: <strong>{fmtDate(c.next_review_date)}</strong> {c.overdue && <OverdueTag />}</span>
          <form className="inline-form" onSubmit={(e) => { e.preventDefault(); post('review', { next_review_date: form.review }, 'PATCH') }}>
            <input type="date" aria-label={t('case.reschedule')} value={form.review || ''} onChange={(e) => setForm({ ...form, review: e.target.value })} />
            <button type="submit" className="ghost small" disabled={busy}>{t('case.reschedule')}</button>
          </form>
        </div>
        <form className="subform" onSubmit={(e) => { e.preventDefault(); post('outcome', { result: form.result, note: form.note }) }}>
          <h4>{t('case.closeTitle')}</h4>
          <div className="indicator-grid two">
            <Field label={t('case.outcome')} htmlFor="outcome">
              <select id="outcome" value={form.result || ''} onChange={(e) => setForm({ ...form, result: e.target.value })} required>
                <option value="" disabled>—</option>
                {OUTCOMES.map((o) => <option key={o} value={o}>{t(`outcomes.${o}`)}</option>)}
              </select>
            </Field>
            <Field label={t('common.notes')} htmlFor="onote">
              <input id="onote" value={form.note || ''} onChange={(e) => setForm({ ...form, note: e.target.value })} required minLength={3} />
            </Field>
          </div>
          <ErrorNote error={error} />
          <button className="primary" type="submit" disabled={busy}>{t('case.close')}</button>
        </form>
      </section>
    )
  }

  // closed
  const outcome = c.outcomes[c.outcomes.length - 1]
  return (
    <section className="card workflow">
      <h3>{t('case.closedTitle')}</h3>
      {outcome && <p><strong>{t(`outcomes.${outcome.result}`)}</strong> · {outcome.note}</p>}
      <ActionList c={c} reload={reload} readOnly />
      {c.source === 'student' && (
        <div className="feedback-view">
          <h4>{t('case.feedbackTitle')}</h4>
          {c.feedback ? (
            <>
              <p><Stars value={c.feedback.rating} /> <span className="muted small">{t('feedback.stars', { n: c.feedback.rating })}</span></p>
              {c.feedback.comment && <blockquote>{c.feedback.comment}</blockquote>}
            </>
          ) : <p className="muted small">{t('case.feedbackNone')}</p>}
        </div>
      )}
      <form className="subform" onSubmit={(e) => { e.preventDefault(); post('reopen', { reason: form.reason }) }}>
        <h4>{t('case.reopenTitle')}</h4>
        <input aria-label={t('common.reason')} value={form.reason || ''} onChange={(e) => setForm({ ...form, reason: e.target.value })} required minLength={3} />
        <ErrorNote error={error} />
        <button type="submit" disabled={busy}>{t('case.reopen')}</button>
      </form>
    </section>
  )
}

// Move a case to another advisor, so it never depends on one person being present.
function Reassign({ c, reload }) {
  const { t } = useI18n()
  const [advisors, setAdvisors] = useState([])
  const [target, setTarget] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => { api('/workload').then((w) => setAdvisors(w.advisors.map((a) => a.advisor))) }, [])
  const options = advisors.filter((a) => a.id !== c.owner?.id && (!c.sensitive || a.can_view_sensitive))
  if (c.status === 'closed' || options.length === 0) return null

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true); setError(null)
    try {
      await api(`/cases/${c.id}/reassign`, { method: 'POST', body: { owner_id: Number(target) } })
      setTarget('')
      await reload()
    } catch (err) { setError(err) } finally { setBusy(false) }
  }
  return (
    <form className="reassign" onSubmit={submit}>
      <h3>{t('case.reassignTitle')}</h3>
      <div className="inline-form">
        <select aria-label={t('case.reassignTo')} value={target} onChange={(e) => setTarget(e.target.value)} required>
          <option value="" disabled>{t('case.reassignTo')}</option>
          {options.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        <button type="submit" className="small" disabled={busy || !target}>{t('case.reassign')}</button>
      </div>
      <ErrorNote error={error} />
    </form>
  )
}

function ActionList({ c, reload, readOnly }) {
  const { t, fmtDate } = useI18n()
  if (!c.actions.length) return <p className="muted">{t('case.noActions')}</p>
  const toggle = async (a) => {
    await api(`/actions/${a.id}`, { method: 'PATCH', body: { status: a.status === 'done' ? 'open' : 'done', comment: a.comment } })
    reload()
  }
  return (
    <ul className="action-list">
      {c.actions.map((a) => (
        <li key={a.id} className={a.status === 'done' ? 'done' : ''}>
          <div>
            <strong>{a.description}</strong>
            <div className="small muted">{a.owner.name} · {t('common.due', { date: fmtDate(a.due_date) })} {a.overdue && <OverdueTag />}</div>
            {a.comment && <div className="small">“{a.comment}”</div>}
          </div>
          {readOnly ? <span className="badge">{t(a.status === 'done' ? 'case.done' : 'case.open')}</span> : (
            <button type="button" className="ghost small" onClick={() => toggle(a)}>{t(a.status === 'done' ? 'case.open' : 'case.done')}</button>
          )}
        </li>
      ))}
    </ul>
  )
}

export default function CasePage() {
  const { id } = useParams()
  const { t, fmtDate, fmtDateTime, resName } = useI18n()
  const [c, setC] = useState(null)
  const [error, setError] = useState(null)

  const reload = () => api(`/cases/${id}`).then(setC).catch(setError)
  useEffect(() => { setC(null); reload() }, [id])

  if (error) return <ErrorNote error={error} />
  if (!c) return <Loading />

  return (
    <>
      <div className="case-header">
        <Link to="/cases" className="back">← {t('nav.worklist')}</Link>
        <div className="case-title">
          <h1>{c.reference}</h1>
          <Status value={c.status} /> <Urgency value={c.urgency} /> {c.sensitive && <SensitiveTag />}
        </div>
        <p className="muted">
          <Link to={`/students/${c.student.id}`}>{c.student.full_name}</Link> · {classLabel(t, c.student)}
          {' · '}<Category value={c.category} />
          {c.owner && <> · {t('common.owner')}: {c.owner.name}</>}
        </p>
      </div>
      <Stepper status={c.status} />

      <div className="case-grid">
        <aside className="card context">
          <h2>{t('case.context')}</h2>
          <p className="small muted">
            {c.source === 'student' ? t('case.requestedBy') : t('case.reportedBy', { name: c.created_by.name })} · {fmtDateTime(c.created_at)}
          </p>
          <blockquote>{c.description}</blockquote>
          <p className="small contact-line">
            {c.student_contact.channel
              ? <>{t('case.contact')}: <strong>{t(`settings.channels.${c.student_contact.channel}`)}</strong>
                {c.student_contact.time && <> · {t(`settings.times.${c.student_contact.time}`)}</>}</>
              : <span className="muted">{t('case.contactNone')}</span>}
          </p>
          {c.requested_category && <p className="small">{t('fields.category')}: <strong>{t(`categories.${c.requested_category}`)}</strong></p>}
          {c.self_urgency && <p className="small">{t('fields.self_urgency')}: <Urgency value={c.self_urgency} /></p>}
          {c.tags.length > 0 && (
            <>
              <h3>{t('case.tags')}</h3>
              <div className="flag-row">{c.tags.map((x) => <span key={x} className="badge tag">{t(`tags.${x}`)}</span>)}</div>
            </>
          )}
          <h3>{t('case.indicators')}</h3>
          <dl className="indicators">
            {Object.entries(c.indicators).map(([k, v]) => (
              <div key={k}><dt>{t(`fields.${k}`)}</dt><dd>{k === 'grade_change' && v > 0 ? `+${v}` : v}</dd></div>
            ))}
          </dl>
          {c.decisions.length > 0 && (
            <>
              <h3>{t('case.decisions')}</h3>
              {c.decisions.map((d) => (
                <p key={d.id} className="small">
                  <strong>{t(`verdicts.${d.verdict}`)}</strong> · {d.advisor?.name}
                  {d.reason && <><br /><em>“{d.reason}”</em></>}
                </p>
              ))}
            </>
          )}
          {c.assessments.map((a) => (
            <div key={a.id}>
              <h3>{t('case.assessment')} <span className="tiny muted">· {t('case.staffOnly')}</span></h3>
              <p className="small">{a.notes}</p>
            </div>
          ))}
          {c.referrals.map((r) => (
            <div key={r.id}>
              <h3>{t('case.referral')}</h3>
              <p className="small"><strong>{resName(r.resource)}</strong> · {r.reason}</p>
            </div>
          ))}
          <Reassign c={c} reload={reload} />
          <p className="tiny muted">{t('case.retain', { date: fmtDate(c.retain_until) })}</p>
        </aside>

        <div className="case-main">
          <Workflow c={c} reload={reload} />
          {c.status !== 'new' && c.suggestion && (
            <details className="card collapsible">
              <summary>{t('why.title')}</summary>
              <WhyPanel suggestion={c.suggestion} />
            </details>
          )}
        </div>

        <aside className="card timeline-card">
          <h2>{t('case.timeline')}</h2>
          <Timeline events={c.timeline} />
        </aside>
      </div>
    </>
  )
}
