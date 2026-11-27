import { Navigate, Route, Routes } from 'react-router-dom'
import { useEffect } from 'react'
import { homeFor, useAuth } from './auth.jsx'
import Layout from './components/Layout.jsx'
import { Loading } from './components/ui.jsx'
import { useI18n } from './i18n/index.jsx'
import { Audit, DemoData, Resources, Rules } from './pages/Admin.jsx'
import CasePage from './pages/CasePage.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import NewConcern from './pages/NewConcern.jsx'
import PilotEvaluation from './pages/PilotEvaluation.jsx'
import NewRequest from './pages/NewRequest.jsx'
import Settings from './pages/Settings.jsx'
import StudentFile from './pages/StudentFile.jsx'
import Team from './pages/Team.jsx'
import Worklist from './pages/Worklist.jsx'

// Screens check the role for navigation; the API enforces the same rules independently.
function Only({ roles, children }) {
  const { user } = useAuth()
  return roles.includes(user.role) ? children : <Navigate to={homeFor(user.role)} replace />
}

// Applies the signed-in person's saved display settings: text size, contrast and language.
function useApplyPreferences(user) {
  const { setLang } = useI18n()
  const p = user?.preferences
  useEffect(() => {
    const root = document.documentElement
    root.dataset.textSize = p?.text_size || 'normal'
    root.dataset.contrast = p?.high_contrast ? 'high' : 'normal'
    if (p?.language) setLang(p.language)
  }, [user?.id, p?.text_size, p?.high_contrast, p?.language, setLang])
}

export default function App() {
  const { user, ready } = useAuth()
  useApplyPreferences(user)
  if (!ready) return <Loading />

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/home" element={<Home />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/request/new" element={<Only roles={['student']}><NewRequest /></Only>} />
        <Route path="/concern/new" element={<Only roles={['teacher']}><NewConcern /></Only>} />
        <Route path="/team" element={<Only roles={['advisor']}><Team /></Only>} />
        <Route path="/cases" element={<Only roles={['advisor']}><Worklist /></Only>} />
        <Route path="/cases/:id" element={<Only roles={['advisor']}><CasePage /></Only>} />
        <Route path="/students/:id" element={<Only roles={['advisor']}><StudentFile /></Only>} />
        <Route path="/dashboard" element={<Only roles={['advisor', 'admin']}><Dashboard /></Only>} />
        <Route path="/admin/rules" element={<Only roles={['admin']}><Rules /></Only>} />
        <Route path="/admin/resources" element={<Only roles={['admin']}><Resources /></Only>} />
        <Route path="/admin/audit" element={<Only roles={['admin']}><Audit /></Only>} />
        <Route path="/admin/pilot" element={<Only roles={['admin']}><PilotEvaluation /></Only>} />
        <Route path="/admin/demo" element={<Only roles={['admin']}><DemoData /></Only>} />
      </Route>
      <Route path="*" element={<Navigate to={homeFor(user.role)} replace />} />
    </Routes>
  )
}
