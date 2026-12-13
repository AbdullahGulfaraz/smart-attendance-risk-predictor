import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api.js'
import CourseForm from '../components/CourseForm.jsx'
import SemesterForm from '../components/SemesterForm.jsx'
import { Alert, Field, Form, Loading, RiskBadge } from '../components/ui.jsx'
import { date, percent, plural } from '../format.js'
import { useApi } from '../hooks.js'

function Holidays({ semester, reload }) {
  const empty = { name: '', start_date: '', end_date: '' }
  const [values, setValues] = useState(empty)
  const [error, setError] = useState('')
  const set = (key) => (e) => setValues({ ...values, [key]: e.target.value })

  async function add() {
    await api.post(`/semesters/${semester.id}/holidays`, values)
    setValues(empty)
    await reload()
  }
  async function remove(id) {
    try {
      await api.del(`/semesters/${semester.id}/holidays/${id}`)
      await reload()
    } catch (problem) {
      setError(problem.message)
    }
  }

  return (
    <section className="card">
      <h2>Holidays and breaks</h2>
      <p className="muted">Classes on these dates are not counted.</p>
      <Alert>{error}</Alert>
      <ul className="plain">
        {semester.holidays.map((h) => (
          <li key={h.id}>
            <span>
              <b>{h.name}</b> {date(h.start_date)}{h.end_date !== h.start_date && ` to ${date(h.end_date)}`}
            </span>
            <button className="link danger" onClick={() => remove(h.id)}>Remove</button>
          </li>
        ))}
      </ul>
      <Form onSubmit={add} submitLabel="Add holiday">
        <div className="grid-3">
          <Field label="Name"><input value={values.name} onChange={set('name')} required maxLength={80} /></Field>
          <Field label="From"><input type="date" value={values.start_date} onChange={set('start_date')} min={semester.start_date} max={semester.end_date} required /></Field>
          <Field label="To (optional)"><input type="date" value={values.end_date} onChange={set('end_date')} min={values.start_date || semester.start_date} max={semester.end_date} /></Field>
        </div>
      </Form>
    </section>
  )
}

export default function SemesterDetail() {
  const { id } = useParams()
  const { data, error, loading, reload } = useApi(`/semesters/${id}`)
  const [panel, setPanel] = useState(null) // 'edit' | 'course' | null
  const navigate = useNavigate()

  if (loading) return <Loading />
  if (error) return <Alert>{error}</Alert>
  if (!data) return <Loading />
  const { semester, courses } = data

  async function saveSemester(values) {
    await api.put(`/semesters/${id}`, values)
    await reload()
    setPanel(null)
  }
  async function addCourse(values) {
    await api.post(`/semesters/${id}/courses`, values)
    await reload()
    setPanel(null)
  }
  async function remove() {
    if (!window.confirm(`Delete ${semester.name} with all its courses and attendance?`)) return
    await api.del(`/semesters/${id}`)
    navigate('/semesters')
  }

  return (
    <>
      <div className="title-row">
        <div>
          <h1>{semester.name}</h1>
          <p className="muted">
            {date(semester.start_date)} to {date(semester.end_date)}. Teaching ends {date(semester.teaching_end_date)}
            {' '}({plural(semester.exam_weeks, 'exam week', 'exam weeks')}), {plural(semester.teaching_weekdays, 'teaching day', 'teaching days')}.
          </p>
        </div>
        <div className="actions">
          <button className="button" onClick={() => setPanel('edit')}>Edit semester</button>
          <button className="button danger" onClick={remove}>Delete</button>
        </div>
      </div>

      {panel === 'edit' && <section className="card"><h2>Edit semester</h2><SemesterForm semester={semester} onSave={saveSemester} onCancel={() => setPanel(null)} /></section>}

      <div className="title-row">
        <h2>Courses</h2>
        {panel !== 'course' && <button className="button primary" onClick={() => setPanel('course')}>Add course</button>}
      </div>
      {panel === 'course' && <section className="card"><h2>New course</h2><CourseForm onSave={addCourse} onCancel={() => setPanel(null)} /></section>}
      {!courses.length && panel !== 'course' && <p className="muted">No courses yet.</p>}
      <div className="list">
        {courses.map((c) => (
          <Link to={`/courses/${c.id}`} className="card row" key={c.id}>
            <h3>{c.code} {c.name}</h3>
            <span>{c.weekday_names.join(', ')}. {c.attendance.expected_classes} classes expected</span>
            <span>{percent(c.attendance.attendance_percentage)} <RiskBadge risk={c.prediction?.risk} /></span>
          </Link>
        ))}
      </div>

      <Holidays semester={semester} reload={reload} />
    </>
  )
}
