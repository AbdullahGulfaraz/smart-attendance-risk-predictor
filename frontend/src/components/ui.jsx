import { useState } from 'react'

export const Alert = ({ children, tone = 'risk' }) =>
  children ? <div className={`alert ${tone}`} role="alert">{children}</div> : null

export const Loading = () => <p className="muted" role="status">Loading…</p>

export const Empty = ({ title, children }) => (
  <div className="empty">
    <h3>{title}</h3>
    {children}
  </div>
)

const RISK = {
  Safe: ['safe', '✓'],
  'Be Careful': ['careful', '!'],
  'At Risk': ['risk', '✕'],
}

/** Status is shown with an icon and words, never with colour alone. */
export function RiskBadge({ risk }) {
  const [tone, icon] = RISK[risk] || ['none', '?']
  return (
    <span className={`badge ${tone}`}>
      <span aria-hidden="true">{icon}</span> {risk || 'No data'}
    </span>
  )
}

export const Field = ({ label, hint, children }) => (
  <label className="field">
    <span>{label}</span>
    {children}
    {hint && <small>{hint}</small>}
  </label>
)

/** Form wrapper: shows server errors and blocks double submits. */
export function Form({ onSubmit, submitLabel, children, className = '', onCancel }) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handle(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await onSubmit(event)
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={handle} className={`form ${className}`}>
      {children}
      <Alert>{error}</Alert>
      <div className="actions">
        <button className="button primary" disabled={busy}>{busy ? 'Please wait…' : submitLabel}</button>
        {onCancel && <button type="button" className="button" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  )
}

export const SemesterPicker = ({ semesters, selected, choose }) => (
  <label className="picker">
    <span>Semester</span>
    <select value={selected?.id || ''} onChange={(e) => choose(Number(e.target.value))}>
      {semesters.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
    </select>
  </label>
)
