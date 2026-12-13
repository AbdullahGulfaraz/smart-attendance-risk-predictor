/** The class register: one cell per class in the semester. */
export default function RegisterStrip({ a, legend = false }) {
  const left = a.status === 'cannot_recover' ? 0 : a.can_miss
  const cells = [
    ...Array(a.attended).fill('attended'),
    ...Array(a.absences).fill('absent'),
    ...Array(a.remaining_classes - left).fill('needed'),
    ...Array(left).fill('spare'),
  ]
  const summary = `${a.attended} attended, ${a.absences} missed, ${a.remaining_classes} remaining, of which ${left} can be missed`

  return (
    <div>
      <div className="register" role="img" aria-label={summary} title={summary}>
        {cells.map((kind, i) => <i key={i} className={kind} />)}
      </div>
      {legend && (
        <ul className="legend">
          <li><i className="attended" /> Attended ({a.attended})</li>
          <li><i className="absent" /> Missed ({a.absences})</li>
          <li><i className="needed" /> Still to attend ({a.remaining_classes - left})</li>
          <li><i className="spare" /> Can miss ({left})</li>
        </ul>
      )}
    </div>
  )
}
