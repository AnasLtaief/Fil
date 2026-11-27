import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { ErrorNote, Field, Loading, PageHeader } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

const COUNT_FIELDS = [
  ['institutional_contacts', 'pilotContacts'],
  ['sponsor_meetings', 'pilotSponsors'],
  ['approved_demos', 'pilotDemos'],
  ['staff_onboarded', 'pilotStaff'],
  ['students_invited', 'pilotInvited'],
  ['consenting_active_users', 'pilotActive'],
]

const MEASUREMENT_FIELDS = [
  ['context_retrieval_seconds', 'pilotRetrieval', 0, null, 0.1],
  ['staff_clarity_average', 'pilotStaffClarity', 1, 5, 0.1],
  ['student_usefulness_average', 'pilotStudentUsefulness', 1, 5, 0.1],
  ['privacy_access_incidents', 'pilotIncidents', 0, null, 1],
]

const emptyForm = () => Object.fromEntries(
  [...COUNT_FIELDS, ...MEASUREMENT_FIELDS].map(([key]) => [key, '']),
)

function showRate(value) {
  return value == null ? '—' : `${value}%`
}

function showMeasure(value) {
  return value == null ? '—' : value
}

export default function PilotEvaluation() {
  const { t, fmtDateTime } = useI18n()
  const [data, setData] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [error, setError] = useState(null)
  const [saved, setSaved] = useState(false)
  const [busy, setBusy] = useState(false)

  const load = () => api('/admin/pilot').then(setData).catch(setError)
  useEffect(() => { load() }, [])

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setSaved(false)
    setError(null)
    const body = Object.fromEntries(
      Object.entries(form).map(([key, value]) => [key, value === '' ? null : Number(value)]),
    )
    try {
      await api('/admin/pilot/snapshots', { method: 'POST', body })
      setForm(emptyForm())
      setSaved(true)
      await load()
    } catch (e) {
      setError(e)
    } finally {
      setBusy(false)
    }
  }

  if (data === null) return error ? <ErrorNote error={error} /> : <Loading />

  const { operations, latest, history } = data
  const stages = [
    { key: 'pilotContacts', count: latest?.institutional_contacts, previous: null },
    { key: 'pilotSponsors', count: latest?.sponsor_meetings, previous: latest?.institutional_contacts },
    { key: 'pilotDemos', count: latest?.approved_demos, previous: latest?.sponsor_meetings },
    { key: 'pilotStaff', count: latest?.staff_onboarded, previous: latest?.approved_demos },
    { key: 'pilotInvited', count: latest?.students_invited, previous: latest?.staff_onboarded },
    { key: 'pilotActive', count: latest?.consenting_active_users, previous: latest?.students_invited },
  ]

  return (
    <div className="pilot-page">
      <PageHeader title={t('admin.pilotTitle')} subtitle={t('admin.pilotSubtitle')} />
      <p className="notice">{t('admin.pilotPrivacy')}</p>

      <section className="card pilot-section" style={{ animationDelay: '120ms' }}>
        <h2>{t('admin.pilotFunnel')}</h2>
        <p className="muted small">{t('admin.pilotFunnelHint')}</p>
        {!latest ? <p className="muted">{t('admin.pilotNoSnapshots')}</p> : (
          <div className="table-card">
            <table className="table">
              <thead>
                <tr><th>{t('admin.pilotStage')}</th><th>{t('admin.pilotCount')}</th><th>{t('admin.pilotRate')}</th></tr>
              </thead>
              <tbody>
                {stages.map((stage, index) => (
                  <tr key={stage.key} style={{ animationDelay: `${180 + index * 45}ms` }}>
                    <td>{t(`admin.${stage.key}`)}</td>
                    <td>{stage.count}</td>
                    <td>{stage.previous > 0 ? showRate(Math.round(stage.count * 1000 / stage.previous) / 10) : '—'}</td>
                  </tr>
                ))}
                <tr style={{ animationDelay: `${180 + stages.length * 45}ms` }}>
                  <td>{t('admin.pilotCases')}</td>
                  <td>{t('admin.pilotCasesValue', {
                    count: operations.cases_with_next_step,
                    total: operations.active_cases,
                  })}</td>
                  <td>{t('admin.pilotCasesRate')}: {showRate(operations.next_step_rate)}</td>
                </tr>
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card pilot-section" style={{ animationDelay: '210ms' }}>
        <h2>{t('admin.pilotOperations')}</h2>
        {operations.active_cases === 0 && operations.completed_follow_ups === 0
          ? <p className="muted">{t('admin.pilotNoData')}</p>
          : (
            <div className="tiles pilot-metrics">
              <div className="tile pilot-tile">
                <div className="tile-value">{operations.active_cases}</div>
                <div className="tile-label">{t('admin.pilotActiveCases')}</div>
              </div>
              <div className="tile pilot-tile">
                <div className="tile-value">{showRate(operations.owner_rate)}</div>
                <div className="tile-label">{t('admin.pilotWithOwner')}</div>
                <div className="tile-sub">{operations.cases_with_owner} / {operations.active_cases}</div>
              </div>
              <div className="tile pilot-tile">
                <div className="tile-value">{showRate(operations.next_step_rate)}</div>
                <div className="tile-label">{t('admin.pilotWithNextStep')}</div>
                <div className="tile-sub">{operations.cases_with_next_step} / {operations.active_cases}</div>
              </div>
              <div className="tile pilot-tile">
                <div className="tile-value">{showRate(operations.on_time_rate)}</div>
                <div className="tile-label">{t('admin.pilotOnTime')}</div>
                <div className="tile-sub">{operations.follow_ups_on_time} / {operations.completed_follow_ups}</div>
              </div>
            </div>
          )}
        {latest && (
          <p className="small muted">
            {t('admin.pilotManualMeasures', {
              seconds: showMeasure(latest.context_retrieval_seconds),
              clarity: showMeasure(latest.staff_clarity_average),
              usefulness: showMeasure(latest.student_usefulness_average),
              incidents: latest.privacy_access_incidents,
            })}
          </p>
        )}
      </section>

      <section className="card pilot-section" style={{ animationDelay: '300ms' }}>
        <h2>{t('admin.pilotRecordTitle')}</h2>
        <p className="muted small">{t('admin.pilotRecordHint')}</p>
        <form onSubmit={submit}>
          <div className="pilot-form-grid">
            {COUNT_FIELDS.map(([key, label]) => (
              <Field key={key} label={t(`admin.${label}`)} htmlFor={key}>
                <input id={key} type="number" min="0" step="1" required value={form[key]}
                  onChange={(event) => setForm({ ...form, [key]: event.target.value })} />
              </Field>
            ))}
            {MEASUREMENT_FIELDS.map(([key, label, min, max, step]) => (
              <Field key={key} label={t(`admin.${label}`)} htmlFor={key}>
                <input id={key} type="number" min={min} max={max ?? undefined} step={step}
                  required={key === 'privacy_access_incidents'} value={form[key]}
                  onChange={(event) => setForm({ ...form, [key]: event.target.value })} />
              </Field>
            ))}
          </div>
          <ErrorNote error={error} />
          {saved && <p className="success" role="status">{t('admin.pilotSaved')}</p>}
          <button type="submit" className="primary" disabled={busy}>
            {busy ? t('common.loading') : t('admin.pilotSave')}
          </button>
        </form>
      </section>

      <section className="card table-card pilot-section" style={{ animationDelay: '390ms' }}>
        <h2 className="card-title">{t('admin.pilotHistory')}</h2>
        {history.length === 0 ? <p className="muted pad">{t('admin.pilotNoSnapshots')}</p> : (
          <table className="table pilot-history">
            <thead>
              <tr>
                <th>{t('admin.pilotRecordedAt')}</th>
                {COUNT_FIELDS.map(([key, label]) => <th key={key}>{t(`admin.${label}`)}</th>)}
                <th>{t('admin.pilotRetrieval')}</th>
                <th>{t('admin.pilotStaffClarity')}</th>
                <th>{t('admin.pilotStudentUsefulness')}</th>
                <th>{t('admin.pilotIncidents')}</th>
              </tr>
            </thead>
            <tbody>
              {history.map((snapshot, index) => (
                <tr key={snapshot.recorded_at} style={{ animationDelay: `${180 + index * 45}ms` }}>
                  <td>{fmtDateTime(snapshot.recorded_at)}</td>
                  {COUNT_FIELDS.map(([key]) => <td key={key}>{snapshot[key]}</td>)}
                  <td>{showMeasure(snapshot.context_retrieval_seconds)}</td>
                  <td>{showMeasure(snapshot.staff_clarity_average)}</td>
                  <td>{showMeasure(snapshot.student_usefulness_average)}</td>
                  <td>{snapshot.privacy_access_incidents}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  )
}
