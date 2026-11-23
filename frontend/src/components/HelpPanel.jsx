import { useI18n } from '../i18n/index.jsx'

export default function HelpPanel({ highlight, className = '' }) {
  const { t } = useI18n()
  return (
    <aside className={`help-panel ${highlight ? 'highlight' : ''} ${className}`}>
      <h2>{t('student.help.title')}</h2>
      <p>{t('student.help.body')}</p>
      <ul>
        <li><strong>{t('student.help.emergency')}</strong>: {t('student.help.placeholder')}</li>
        <li><strong>{t('student.help.oncall')}</strong>: {t('student.help.placeholder')}</li>
        <li><strong>{t('student.help.counselling')}</strong>: {t('student.help.seeBelow')}</li>
      </ul>
      <p className="small muted">{t('student.help.note')}</p>
    </aside>
  )
}
