import { percent, verdict } from '../format.js'
import { RiskBadge } from './ui.jsx'

/** Exact arithmetic. Kept visually separate from the AI forecast. */
export function MathPanel({ a }) {
  const v = verdict(a)
  const facts = [
    ['Attendance now', percent(a.attendance_percentage)],
    ['Classes attended', `${a.attended} of ${a.classes_held}`],
    ['Expected in semester', a.total_classes],
    ['Remaining', a.remaining_classes],
    ['Absences allowed in total', a.allowed_absences],
    ['Best possible finish', percent(a.best_possible_percentage)],
  ]
  return (
    <section className="card">
      <h2>Calculated position</h2>
      <p className="source">Exact arithmetic on your numbers</p>
      <div className={`verdict ${v.tone}`}>
        <strong>{v.title}</strong>
        <span>{v.text}</span>
      </div>
      <dl className="facts">
        {facts.map(([label, value]) => (
          <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
        ))}
      </dl>
    </section>
  )
}

const BARS = [['Safe', 'safe'], ['Be Careful', 'careful'], ['At Risk', 'risk']]

/** The Logistic Regression forecast of how the semester will END. */
export function AiPanel({ prediction, a }) {
  return (
    <section className="card ai">
      <h2>AI forecast</h2>
      <p className="source">Logistic Regression estimate of where you will finish</p>
      {!prediction ? (
        <p className="muted">A forecast needs at least one held class.</p>
      ) : (
        <>
          <p className="headline"><RiskBadge risk={prediction.risk} /></p>
          {BARS.map(([name, tone]) => {
            const value = Math.round(prediction.probabilities[name] * 100)
            return (
              <div className="probability" key={name}>
                <span>{name}</span>
                <div className="track"><div className={tone} style={{ width: `${value}%` }} /></div>
                <span className="value">{value}%</span>
              </div>
            )
          })}
          {a.status === 'cannot_recover' && (
            <p className="note">The calculation already settles this course: the requirement cannot be met, whatever the forecast says.</p>
          )}
          <p className="note">
            Safe: likely to finish at least 7 points above the requirement. Be Careful: likely to pass narrowly.
            At Risk is raised early, from a 27% chance, because a missed warning costs more than a false one.
            This is guidance from a model trained on simulated data, not an official decision.
          </p>
        </>
      )}
    </section>
  )
}
