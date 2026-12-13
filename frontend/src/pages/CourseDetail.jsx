import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api.js'
import { TrendChart } from '../components/Charts.jsx'
import CourseForm from '../components/CourseForm.jsx'
import { AiPanel, MathPanel } from '../components/Panels.jsx'
import RegisterStrip from '../components/RegisterStrip.jsx'
import { Alert, Field, Form, Loading, RiskBadge } from '../components/ui.jsx'
import { percent } from '../format.js'
import { useApi } from '../hooks.js'

function AttendanceForm({ course, reload }) {
  const [held, setHeld] = useState(course.attendance.classes_held)
  const [absences, setAbsences] = useState(course.attendance.absences)
  const [saved, setSaved] = useState(false)

  return (
    <section className="card">
      <h2>Update attendance</h2>
      <p className="muted">Totals since the start of the semester. No daily marking.</p>
      <Form submitLabel="Save attendance" onSubmit={async () => {
        setSaved(false)
        await api.post(`/courses/${course.id}/attendance`, { classes_held: Number(held), absences: Number(absences) })
        await reload()
        setSaved(true)
      }}>
        <div className="grid-2">
          <Field label="Classes held so far"><input type="number" min="0" max="400" value={held} onChange={(e) => setHeld(e.target.value)} required /></Field>
          <Field label="Your absences"><input type="number" min="0" max={held} value={absences} onChange={(e) => setAbsences(e.target.value)} required /></Field>
        </div>
      </Form>
      {saved && <p className="saved" role="status">Attendance saved.</p>}
    </section>
  )
}

function Simulator({ course }) {
  const [attend, setAttend] = useState(0)
  const [miss, setMiss] = useState(0)
  const [result, setResult] = useState(null)
  const remaining = course.attendance.remaining_classes

  useEffect(() => {
    let active = true
    const timer = setTimeout(() => {
      api.post(`/courses/${course.id}/simulate`, { attend, miss })
        .then((data) => active && setResult(data))
        .catch(() => active && setResult(null))
    }, 200)
    return () => { active = false; clearTimeout(timer) }
  }, [course.id, course.attendance, attend, miss])

  if (!remaining) return null
  return (
    <section className="card">
      <h2>What if?</h2>
      <p className="muted">Try the coming classes. Nothing is saved.</p>
      <Field label={`Attend ${attend} more`}>
        <input type="range" min="0" max={remaining - miss} value={attend} onChange={(e) => setAttend(Number(e.target.value))} />
      </Field>
      <Field label={`Miss ${miss} more`}>
        <input type="range" min="0" max={remaining - attend} value={miss} onChange={(e) => setMiss(Number(e.target.value))} />
      </Field>
      {result && (
        <p className="outcome">
          Attendance would be <b>{percent(result.attendance.attendance_percentage)}</b>, AI forecast <RiskBadge risk={result.prediction?.risk} />
        </p>
      )}
    </section>
  )
}

export default function CourseDetail() {
  const { id } = useParams()
  const { data: course, error, loading, reload } = useApi(`/courses/${id}`)
  const [editing, setEditing] = useState(false)
  const navigate = useNavigate()

  if (loading) return <Loading />
  if (error) return <Alert>{error}</Alert>
  if (!course) return <Loading />

  async function save(values) {
    await api.put(`/courses/${id}`, values)
    await reload()
    setEditing(false)
  }
  async function remove() {
    if (!window.confirm(`Delete ${course.name} and its attendance history?`)) return
    await api.del(`/courses/${id}`)
    navigate(`/semesters/${course.semester_id}`)
  }

  return (
    <>
      <div className="title-row">
        <div>
          <h1>{course.name}</h1>
          <p className="muted">
            {course.code}, {course.credit_hours} credit hours, {course.weekday_names.join(' and ')}.{' '}
            <Link to={`/semesters/${course.semester_id}`}>Back to semester</Link>
          </p>
        </div>
        <div className="actions">
          <button className="button" onClick={() => setEditing(true)}>Edit course</button>
          <button className="button danger" onClick={remove}>Delete</button>
        </div>
      </div>
      {editing && <section className="card"><h2>Edit course</h2><CourseForm course={course} onSave={save} onCancel={() => setEditing(false)} /></section>}

      <section className="card">
        <RegisterStrip a={course.attendance} legend />
      </section>
      <div className="two">
        <MathPanel a={course.attendance} />
        <AiPanel prediction={course.prediction} a={course.attendance} />
      </div>
      <div className="two">
        <AttendanceForm course={course} reload={reload} />
        <Simulator course={course} />
      </div>
      <section className="card">
        <h2>Attendance over time</h2>
        <TrendChart history={course.history} required={course.required_percentage} />
      </section>
    </>
  )
}
