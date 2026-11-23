import { useEffect, useMemo, useRef, useState } from 'react'
import { useI18n } from '../i18n/index.jsx'

export const initials = (name = '') => name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join('')

const LEVEL_ORDER = ['L1', 'L2', 'L3', 'ING1', 'ING2', 'ING3']

// A student belongs to a class, and a class is a study level + a specialty + a group.
export function classLabel(t, s) {
  return `${s.level} · ${t(`programs.${s.program}`)} · ${t('teacher.classWord')} ${s.class_group}`
}

// Student picker: narrow by level, specialty and class, or just search by ID, then see a card with the choice.
export default function StudentPicker({ students, value, onChange, id = 'student' }) {
  const { t } = useI18n()
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(0)
  const [level, setLevel] = useState('')
  const [program, setProgram] = useState('')
  const [group, setGroup] = useState('')
  const box = useRef(null)
  const input = useRef(null)

  const label = (s) => classLabel(t, s)
  const levels = LEVEL_ORDER.filter((l) => students.some((s) => s.level === l))
  const programs = [...new Set(students.filter((s) => !level || s.level === level).map((s) => s.program))]
  const groups = [...new Set(students.filter((s) => s.level === level && s.program === program).map((s) => s.class_group))].sort()
  const matches = useMemo(() => {
    const q = query.trim().toLowerCase()
    return students.filter((s) =>
      (!level || s.level === level) && (!program || s.program === program) && (!group || s.class_group === group) &&
      (!q || `${s.full_name} ${s.student_number} ${s.pseudonym}`.toLowerCase().includes(q)))
  }, [students, query, level, program, group])

  useEffect(() => { setActive(0) }, [query, level, program, group])
  useEffect(() => {
    const close = (e) => { if (box.current && !box.current.contains(e.target)) setOpen(false) }
    document.addEventListener('mousedown', close)
    return () => document.removeEventListener('mousedown', close)
  }, [])
  useEffect(() => {
    if (!value && input.current) input.current.setCustomValidity(t('teacher.notFound'))
  }, [value, t])

  const pick = (s) => { onChange(s); setQuery(''); setOpen(false) }
  const onKey = (e) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setOpen(true); setActive((i) => Math.min(i + 1, matches.length - 1)) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive((i) => Math.max(i - 1, 0)) }
    else if (e.key === 'Enter' && open && matches[active]) { e.preventDefault(); pick(matches[active]) }
    else if (e.key === 'Escape') setOpen(false)
  }

  if (value) {
    return (
      <div className="student-chip">
        <span className="student-avatar" aria-hidden="true">{initials(value.full_name)}</span>
        <span className="student-chip-text">
          <strong>{value.full_name}</strong>
          <span className="muted small">N° {value.student_number} · {label(value)}</span>
        </span>
        <button type="button" className="link-button" onClick={() => { onChange(null); setTimeout(() => input.current?.focus(), 0) }}>
          {t('teacher.change')}
        </button>
      </div>
    )
  }

  const chooseLevel = (v) => { setLevel(v); setProgram(''); setGroup(''); setOpen(true) }
  const chooseProgram = (v) => { setProgram(v); setGroup(''); setOpen(true) }

  return (
    <div className="picker" ref={box}>
      <div className="picker-filters">
        <label>{t('teacher.level')}
          <select value={level} onChange={(e) => chooseLevel(e.target.value)}>
            <option value="">{t('teacher.all')}</option>
            {levels.map((l) => <option key={l} value={l}>{l}</option>)}
          </select>
        </label>
        <label>{t('teacher.specialty')}
          <select value={program} onChange={(e) => chooseProgram(e.target.value)}>
            <option value="">{t('teacher.all')}</option>
            {programs.map((p) => <option key={p} value={p}>{t(`programs.${p}`)}</option>)}
          </select>
        </label>
        <label>{t('teacher.classLabel')}
          <select value={group} onChange={(e) => { setGroup(e.target.value); setOpen(true) }} disabled={!level || !program}>
            <option value="">{t('teacher.all')}</option>
            {groups.map((g) => <option key={g} value={g}>{t('teacher.classWord')} {g}</option>)}
          </select>
        </label>
      </div>
      <input id={id} ref={input} role="combobox" aria-expanded={open} aria-controls={`${id}-list`} aria-autocomplete="list"
        value={query} placeholder={t('teacher.searchPlaceholder')} autoComplete="off" required
        onChange={(e) => { setQuery(e.target.value); setOpen(true) }} onFocus={() => setOpen(true)} onKeyDown={onKey} />
      {open && (
        <ul className="picker-list" id={`${id}-list`} role="listbox">
          {matches.length === 0 && <li className="picker-empty">{t('teacher.noMatch')}</li>}
          {matches.map((s, i) => (
            <li key={s.id} role="option" aria-selected={i === active} className={i === active ? 'active' : ''}
              onMouseEnter={() => setActive(i)} onMouseDown={(e) => { e.preventDefault(); pick(s) }}>
              <strong>{s.full_name}</strong><span className="muted small">N° {s.student_number} · {label(s)}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
