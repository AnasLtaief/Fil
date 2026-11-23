import { useI18n } from '../i18n/index.jsx'
import { Category, Urgency } from './ui.jsx'

// Renders the engine's trace: which rules matched, on which inputs, against which thresholds.
function Fact({ fact }) {
  const { t } = useI18n()
  if (fact.kind === 'rules') {
    return <li>{t('why.combines', { rules: fact.rules.map((r) => `${r} (${t(`rules.${r}`)})`).join(' + ') })}</li>
  }
  const show = (v) => {
    if (fact.field === 'category') return t(`categories.${v}`)
    if (fact.field === 'tags') return t(`tags.${v}`)
    if (fact.field === 'self_urgency') return t(`urgency.${v}`)
    return v
  }
  if (fact.op === 'eq' || fact.op === 'contains') {
    return <li><span className="fact-field">{t(`fields.${fact.field}`)}</span> {t(`ops.${fact.op}`)} <strong>{show(fact.threshold)}</strong></li>
  }
  return (
    <li>
      <span className="fact-field">{t(`fields.${fact.field}`)}</span>: <strong>{fact.actual}</strong>{' '}
      <span className="muted">({t('why.threshold', { op: t(`ops.${fact.op}`), value: fact.threshold })})</span>
    </li>
  )
}

export default function WhyPanel({ suggestion }) {
  const { t } = useI18n()
  if (!suggestion) return null
  return (
    <div className="why-panel">
      <div className="suggestion-head">
        <div>
          <span className="eyebrow">{t('why.suggested')}</span>
          {suggestion.manual_review
            ? <p className="suggestion-main">{t('rules.R0')}</p>
            : <p className="suggestion-main"><Category value={suggestion.category} /></p>}
          {suggestion.resource_type && (
            <p className="small">{t('why.resource')}: {t(`resourceTypes.${suggestion.resource_type}`)}</p>
          )}
        </div>
        <div className="suggestion-urgency">
          <span className="eyebrow">{t('why.urgency')}</span>
          <Urgency value={suggestion.urgency} />
        </div>
      </div>

      {suggestion.flags?.length > 0 && (
        <div className="flag-row">{suggestion.flags.map((f) => <span key={f} className="badge flag">{t(`flags.${f}`)}</span>)}</div>
      )}
      {suggestion.secondary?.length > 0 && (
        <p className="small">{t('why.also')}: {suggestion.secondary.map((c) => t(`categories.${c}`)).join(', ')}</p>
      )}

      <h3>{t('why.title')}</h3>
      {suggestion.manual_review && suggestion.trace.every((x) => x.rule === 'R0')
        ? <p>{t('why.noMatch')}</p>
        : (
          <ol className="trace">
            {suggestion.trace.filter((x) => x.rule !== 'R0').map((step) => (
              <li key={step.rule}>
                <div className="trace-rule"><span className="rule-code">{step.rule}</span> {t(`rules.${step.rule}`)}</div>
                <ul className="facts">{step.facts.map((f, i) => <Fact key={i} fact={f} />)}</ul>
                <div className="small muted">
                  → {[
                    step.effect?.category && t(`categories.${step.effect.category}`),
                    step.effect?.urgency && t('why.setsUrgency', { u: t(`urgency.${step.effect.urgency}`) }),
                    step.effect?.raise_urgency && t('why.raises', { n: step.effect.raise_urgency }),
                    ...(step.effect?.flags || []).map((f) => t(`flags.${f}`)),
                  ].filter(Boolean).join(' · ')}
                </div>
              </li>
            ))}
          </ol>
        )}
      <p className="disclaimer"><span aria-hidden="true">ⓘ</span> {t('why.disclaimer')}</p>
      <p className="tiny muted">{t('why.version', { v: suggestion.rules_version })}</p>
    </div>
  )
}
