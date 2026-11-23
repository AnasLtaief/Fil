import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, getToken, setToken } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    if (!getToken()) { setReady(true); return }
    api('/auth/me').then(setUser).catch(() => setToken(null)).finally(() => setReady(true))
  }, [])

  useEffect(() => {
    const onLogout = () => setUser(null)
    window.addEventListener('fil:logout', onLogout)
    return () => window.removeEventListener('fil:logout', onLogout)
  }, [])

  const login = useCallback(async (email, password) => {
    const res = await api('/auth/login', { method: 'POST', body: { email, password } })
    setToken(res.token)
    setUser(res.user)
    return res.user
  }, [])

  const logout = useCallback(() => { setToken(null); setUser(null) }, [])
  // Keeps the signed-in user's saved preferences in step with what the server returned.
  const setPreferences = useCallback((preferences) => setUser((u) => (u ? { ...u, preferences } : u)), [])

  return <AuthContext.Provider value={{ user, ready, login, logout, setPreferences }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)

export const homeFor = (role) => (['student', 'teacher', 'advisor', 'admin'].includes(role) ? '/home' : '/login')
