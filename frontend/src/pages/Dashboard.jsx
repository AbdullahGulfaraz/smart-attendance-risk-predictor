import { Link } from 'react-router-dom'
import { AbsenceChart, CourseAttendanceChart } from '../components/Charts.jsx'
import RegisterStrip from '../components/RegisterStrip.jsx'
import { Alert, Empty, Loading, RiskBadge, SemesterPicker } from '../components/ui.jsx'
import { percent, plural, verdict } from '../format.js'
import { useApi, useSemesterChoice } from '../hooks.js'

export default function Dashboard() {
  const choice = useSemesterChoice()
  const { semesters, selected } = choice
  const { data, error, loading } = useApi(selected ? `/semesters/${selected.id}` : null)

  if (choice.loading || loading) return <Loading />
  if (choice.error || error) return <Alert>{choice.error || error}</Alert>
  if (!semesters?.length) {
    return (
      <Empty title="Start with your semester">
        <p>Add its dates and holidays, then your courses.</p>
        <Link className="button primary" to="/semesters">Create a semester</Link>
      </Empty>
    )
  }
  if (!data) return <Loading />

  const { overall, courses } = data
  const progress = overall.expected_classes ? Math.round((100 * overall.classes_held) / overall.expected_classes) : 0

  return (
    <>
      <div className="title-row">
        <h1>Dashboard</h1>
        <SemesterPicker {...choice} />
      </div>

      {!courses.length ? (
        <Empty title="No courses in this semester">
          <Link className="button primary" to={`/semesters/${selected.id}`}>Add courses</Link>
        </Empty>
      ) : (
        <>
          <section className="card overview">
            <div className="big">
              <span>Overall attendance</span>
              <strong>{percent(overall.attendance_percentage)}</strong>
              <span>{overall.attended} of {plural(overall.classes_held, 'class')} attended</span>
            </div>
            <dl className="facts">
              <div><dt>Absences</dt><dd>{overall.absences}</dd></div>
              <div><dt>Courses below requirement</dt><dd>{overall.below_requirement}</dd></div>
              <div><dt>Semester classes held</dt><dd>{overall.classes_held} of {overall.expected_classes}</dd></div>
            </dl>
            <div className="progress">
              <span>Semester progress {progress}%</span>
              <div className="track"><div style={{ width: `${progress}%` }} /></div>
            </div>
            <div className="risk-counts">
              <span>AI forecast by course</span>
              {Object.entries(overall.risk_counts).filter(([, n]) => n).map(([risk, n]) => (
                <p key={risk}><b>{n}</b> <RiskBadge risk={risk === 'No data' ? null : risk} /></p>
              ))}
            </div>
          </section>

          <h2>Courses</h2>
          <div className="course-list">
            {courses.map((c) => {
              const v = verdict(c.attendance)
              return (
                <Link to={`/courses/${c.id}`} className="card course" key={c.id}>
                  <div>
                    <h3>{c.name}</h3>
                    <p className="muted">{c.code}, {c.weekday_names.join(' and ')}</p>
                  </div>
                  <strong className="pct">{percent(c.attendance.attendance_percentage)}</strong>
                  <RegisterStrip a={c.attendance} />
                  <p className={`calc ${v.tone}`}><span>Calculated:</span> {v.title}</p>
                  <p className="forecast"><span>AI forecast:</span> <RiskBadge risk={c.prediction?.risk} /></p>
                </Link>
              )
            })}
          </div>

          <div className="two">
            <section className="card"><h2>Attendance by course</h2><CourseAttendanceChart courses={courses} /></section>
            <section className="card"><h2>Absences used</h2><AbsenceChart courses={courses} /></section>
          </div>
        </>
      )}
    </>
  )
}
