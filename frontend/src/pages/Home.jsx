import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Category, Loading, OverdueTag, PageHeader, SensitiveTag, Status, Tile, Urgency, greetingKey, firstName } from '../components/ui.jsx'
import { useI18n } from '../i18n/index.jsx'
import StudentHome from './StudentHome.jsx'
import TeacherHome from './TeacherHome.jsx'

// Advisor: what needs attention first, with counts that open the matching list.
function AdvisorHome() {
  const { t } = useI18n()
  const { user } = useAuth()
  const [h, setH] = useState(null)
  useEffect(() => { api('/home').then(setH) }, [])

  return (
    <>
      <PageHeader title={t(`home.greeting.${greetingKey()}`, { name: firstName(user.name) })} subtitle={t('home.advisor.subtitle')} />
      {h === null ? <Loading /> : (
        <>
          <div className="tiles">
            <Tile label={t('home.advisor.toDecide')} value={h.to_decide} to="/cases?status=new" />
            <Tile label={t('home.advisor.myCases')} value={h.my_open_cases} to="/cases?mine=1" />
            <Tile label={t('home.advisor.myOverdue')} value={h.my_overdue} to="/cases?mine=1&overdue=1" tone={h.my_overdue ? 'alert' : null} />
            <Tile label={t('home.advisor.reviews')} value={h.reviews_this_week} to="/cases?mine=1" />
            <Tile label={t('home.advisor.myActions')} value={h.my_actions_open} />
          </div>
          <section className="card table-card">
            <h2 className="card-title">{t('home.advisor.focus')}</h2>
            {h.focus.length === 0 ? <p className="muted pad">{t('home.advisor.focusEmpty')}</p> : (
              <table className="table">
                <thead>
                  <tr><th>{t('common.reference')}</th><th>{t('common.student')}</th><th>{t('common.category')}</th>
                    <th>{t('common.urgency')}</th><th>{t('common.status')}</th><th>{t('common.owner')}</th></tr>
                </thead>
                <tbody>
                  {h.focus.map((c) => (
                    <tr key={c.id} className={c.overdue ? 'row-overdue' : ''}>
                      <td><Link to={`/cases/${c.id}`} className="ref-link">{c.reference}</Link> {c.overdue && <OverdueTag />}</td>
                      <td>{c.student.full_name}</td>
                      <td><Category value={c.category} /> {c.sensitive && <SensitiveTag />}</td>
                      <td><Urgency value={c.urgency} /></td>
                      <td><Status value={c.status} /></td>
                      <td>{c.owner?.name || <span className="muted">{t('common.unassigned')}</span>}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            <p className="pad"><Link to="/cases">{t('home.advisor.seeAll')} →</Link></p>
          </section>
        </>
      )}
    </>
  )
}

function AdminHome() {
  const { t } = useI18n()
  const { user } = useAuth()
  const [h, setH] = useState(null)
  useEffect(() => { api('/home').then(setH) }, [])
  return (
    <>
      <PageHeader title={t(`home.greeting.${greetingKey()}`, { name: firstName(user.name) })} subtitle={t('home.admin.subtitle')} />
      {h === null ? <Loading /> : (
        <div className="tiles">
          <Tile label={t('home.admin.cases')} value={h.cases_total} to="/dashboard" />
          <Tile label={t('home.admin.rules')} value={h.rules} to="/admin/rules" />
          <Tile label={t('home.admin.resources')} value={h.resources} to="/admin/resources" />
        </div>
      )}
    </>
  )
}

export default function Home() {
  const { user } = useAuth()
  if (user.role === 'student') return <StudentHome />
  if (user.role === 'teacher') return <TeacherHome />
  if (user.role === 'advisor') return <AdvisorHome />
  return <AdminHome />
}
