import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import StudentPicker from '../components/StudentPicker.jsx'
import { ErrorNote, Field, PageHeader } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'

const TAGS = ['disengagement', 'behaviour_change', 'personal_difficulty', 'missed_exams', 'late_submissions',
  'isolation', 'financial_concern', 'career_doubt']

const empty = { student_id: '', description: '', tags: [], absences_30d: 0, grade_change: 0, missed_deadlines: 0 }

export default function NewConcern() {
  const { t } = useI18n()
  const navigate = useNavigate()
  const [students, setStudents] = useState([])
  const [form, setForm] = useState(empty)
  const [error, setError] = useState(null)

  useEffect(() => { api('/students').then(setStudents) }, [])

  const chosen = students.find((x) => x.id === Number(form.student_id)) || null
  const chooseStudent = (s) =>
    setForm({ ...form, student_id: s ? String(s.id) : '', absences_30d: s?.absences_30d ?? 0,
      grade_change: s?.grade_change ?? 0, missed_deadlines: s?.missed_deadlines ?? 0 })
  const toggleTag = (tag) =>
    setForm({ ...form, tags: form.tags.includes(tag) ? form.tags.filter((x) => x !== tag) : [...form.tags, tag] })

  const submit = async (e) => {
    e.preventDefault()
    setError(null)
    try {
      const res = await api('/concerns', { method: 'POST', body: {
        ...form, student_id: Number(form.student_id), absences_30d: Number(form.absences_30d),
        grade_change: Number(form.grade_change), missed_deadlines: Number(form.missed_deadlines) } })
      navigate('/home', { state: { sent: res.reference } })
    } catch (err) { setError(err) }
  }

  return (
    <>
      <PageHeader title={t('teacher.title')} subtitle={t('teacher.subtitle')} />
      <section className="card narrow-form">
        <form onSubmit={submit}>
          <Field label={t('teacher.studentLabel')} htmlFor="student">
            <StudentPicker students={students} value={chosen} onChange={chooseStudent} />
          </Field>
          <fieldset className="field">
            <legend>{t('teacher.observations')}</legend>
            <div className="tag-grid">
              {TAGS.map((tag) => (
                <label key={tag} className="checkbox">
                  <input type="checkbox" checked={form.tags.includes(tag)} onChange={() => toggleTag(tag)} />
                  <span>{t(`tags.${tag}`)}</span>
                </label>
              ))}
            </div>
          </fieldset>
          <fieldset className="field">
            <legend>{t('teacher.indicators')}</legend>
            <p className="hint">{t('teacher.indicatorsHint')}</p>
            <div className="indicator-grid">
              <Field label={t('fields.absences_30d')} htmlFor="abs">
                <input id="abs" type="number" min="0" max="60" value={form.absences_30d}
                  onChange={(e) => setForm({ ...form, absences_30d: e.target.value })} />
              </Field>
              <Field label={t('fields.grade_change')} htmlFor="grade">
                <input id="grade" type="number" step="any" min="-20" max="20" value={form.grade_change}
                  onChange={(e) => setForm({ ...form, grade_change: e.target.value })} />
              </Field>
              <Field label={t('fields.missed_deadlines')} htmlFor="dl">
                <input id="dl" type="number" min="0" max="30" value={form.missed_deadlines}
                  onChange={(e) => setForm({ ...form, missed_deadlines: e.target.value })} />
              </Field>
            </div>
          </fieldset>
          <Field label={t('teacher.description')} htmlFor="obs">
            <textarea id="obs" rows={4} minLength={10} value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })} required />
          </Field>
          <ErrorNote error={error} />
          <button className="primary" type="submit">{t('teacher.send')}</button>
        </form>
      </section>
    </>
  )
}
