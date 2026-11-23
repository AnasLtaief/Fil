import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import en from './en.js'
import fr from './fr.js'

const dictionaries = { en, fr }
const STORAGE_KEY = 'fil.lang'

function initialLanguage() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved && dictionaries[saved]) return saved
  } catch { /* storage unavailable */ }
  return (navigator.language || 'en').toLowerCase().startsWith('fr') ? 'fr' : 'en'
}

function lookup(dict, key) {
  return key.split('.').reduce((node, part) => (node == null ? undefined : node[part]), dict)
}

const I18nContext = createContext(null)

export function I18nProvider({ children }) {
  const [lang, setLang] = useState(initialLanguage)

  useEffect(() => {
    document.documentElement.lang = lang
    try { localStorage.setItem(STORAGE_KEY, lang) } catch { /* ignore */ }
  }, [lang])

  const value = useMemo(() => {
    // t('case.steps.new') or t('common.due', { date: '…' }). Falls back to English, then to the key.
    const t = (key, params) => {
      let text = lookup(dictionaries[lang], key) ?? lookup(en, key) ?? key
      if (params && typeof text === 'string') {
        for (const [k, v] of Object.entries(params)) text = text.replaceAll(`{${k}}`, String(v))
      }
      return text
    }
    const locale = lang === 'fr' ? 'fr-FR' : 'en-GB'
    const fmtDate = (value) =>
      value ? new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', year: 'numeric' }).format(new Date(value)) : '—'
    const fmtDateTime = (value) =>
      value ? new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date(value)) : '—'
    // Name of a resource in the current language (resources carry both names).
    const resName = (r) => (r ? (lang === 'fr' ? r.name_fr : r.name_en) : '—')
    return { lang, setLang, t, fmtDate, fmtDateTime, resName }
  }, [lang])

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>
}

export const useI18n = () => useContext(I18nContext)
