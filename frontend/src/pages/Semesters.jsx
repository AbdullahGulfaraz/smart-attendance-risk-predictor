import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import SemesterForm from '../components/SemesterForm.jsx'
import { Alert, Empty, Loading } from '../components/ui.jsx'
import { date, plural } from '../format.js'
import { useApi } from '../hooks.js'

export default function Semesters() {
  const { data, error, loading } = useApi('/semesters')
  const [adding, setAdding] = useState(false)
  const navigate = useNavigate()

  async function create(values) {
    const semester = await api.post('/semesters', values)
    navigate(`/semesters/${semester.id}`)
  }

  if (loading) return <Loading />
  return (
    <>
      <div className="title-row">
        <h1>Semesters</h1>
        {!adding && <button className="button primary" onClick={() => setAdding(true)}>New semester</button>}
      </div>
      <Alert>{error}</Alert>
      {adding && <section className="card"><h2>New semester</h2><SemesterForm onSave={create} onCancel={() => setAdding(false)} /></section>}
      {data?.length === 0 && !adding && <Empty title="No semesters yet"><p>Create one to begin.</p></Empty>}
      <div className="list">
        {data?.map((s) => (
          <Link to={`/semesters/${s.id}`} className="card row" key={s.id}>
            <h3>{s.name}</h3>
            <span>{date(s.start_date)} to {date(s.end_date)}</span>
            <span className="muted">{plural(s.course_count, 'course', 'courses')}</span>
          </Link>
        ))}
      </div>
    </>
  )
}
