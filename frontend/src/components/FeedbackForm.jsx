import { useState } from 'react'
import { api } from '../api.js'
import { useI18n } from '../i18n/index.jsx'
import { ErrorNote } from './ui.jsx'

// Shown to the student once a request is closed. One answer per request.
export default function FeedbackForm({ reference, onDone }) {
  const { t } = useI18n()
  const [rating, setRating] = useState(0)
  const [comment, setComment] = useState('')
  const [error, setError] = useState(null)
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setBusy(true); setError(null)
    try {
      await api(`/requests/${reference}/feedback`, { method: 'POST', body: { rating, comment: comment || null } })
      onDone()
    } catch (err) { setError(err) } finally { setBusy(false) }
  }

  return (
    <form className="feedback-form" onSubmit={submit}>
      <h3>{t('feedback.title')}</h3>
      <p className="muted small">{t('feedback.hint')}</p>
      <fieldset className="field">
        <legend>{t('feedback.rating')}</legend>
        <div className="stars">
          {[1, 2, 3, 4, 5].map((n) => (
            <label key={n} className="star">
              <input type="radio" name={`rating-${reference}`} className="sr-only" value={n}
                checked={rating === n} onChange={() => setRating(n)} />
              <span className="glyph" aria-hidden="true">{n <= rating ? '★' : '☆'}</span>
              <span className="sr-only">{t('feedback.stars', { n })}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <div className="field">
        <label htmlFor={`fb-${reference}`}>{t('feedback.comment')}</label>
        <textarea id={`fb-${reference}`} rows={2} maxLength={500} value={comment} onChange={(e) => setComment(e.target.value)} />
      </div>
      <ErrorNote error={error} />
      <button className="primary" type="submit" disabled={busy || rating === 0}>{t('feedback.send')}</button>
    </form>
  )
}
