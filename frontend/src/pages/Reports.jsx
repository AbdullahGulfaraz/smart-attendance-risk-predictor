import { useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Alert, Empty, Loading, RiskBadge, SemesterPicker } from '../components/ui.jsx'
import { date, percent, verdict } from '../format.js'
import { useApi, useSemesterChoice } from '../hooks.js'

export default function Reports() {
  const { user } = useAuth()
  const choice = useSemesterChoice()
  const { data, error, loading } = useApi(choice.selected ? `/semesters/${choice.selected.id}` : null)
  const [problem, setProblem] = useState('')

  if (choice.loading || loading) return <Loading />
  if (choice.error || error) return <Alert>{choice.error || error}</Alert>
  if (!choice.semesters?.length) return <Empty title="Nothing to report yet"><p>Create a semester first.</p></Empty>
  if (!data) return <Loading />

  const download = () =>
    api.download(`/semesters/${choice.selected.id}/report.csv`, 'attendance_report.csv')
      .catch((e) => setProblem(e.message))

  return (
    <>
      <div className="title-row">
        <h1>Attendance report</h1>
        <div className="actions no-print">
          <SemesterPicker {...choice} />
          <button className="button" onClick={download}>Download CSV</button>
          <button className="button primary" onClick={() => window.print()}>Print or save PDF</button>
        </div>
      </div>
      <Alert>{problem}</Alert>
      <section className="card">
        <p>
          <b>{user.full_name}</b> {user.registration_no}. {data.semester.name}, {date(data.semester.start_date)} to {date(data.semester.end_date)}.
          Overall attendance <b>{percent(data.overall.attendance_percentage)}</b>.
        </p>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Course</th><th>Held</th><th>Absences</th><th>Attendance</th><th>Required</th>
                <th>Can miss</th><th>Calculated</th><th>AI forecast</th>
              </tr>
            </thead>
            <tbody>
              {data.courses.map((c) => (
                <tr key={c.id}>
                  <td><b>{c.code}</b><br />{c.name}</td>
                  <td>{c.attendance.classes_held}</td>
                  <td>{c.attendance.absences}</td>
                  <td>{percent(c.attendance.attendance_percentage)}</td>
                  <td>{c.required_percentage}%</td>
                  <td>{c.attendance.can_miss}</td>
                  <td>{verdict(c.attendance).title}</td>
                  <td><RiskBadge risk={c.prediction?.risk} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!data.courses.length && <p className="muted">No courses in this semester.</p>}
      </section>
    </>
  )
}
