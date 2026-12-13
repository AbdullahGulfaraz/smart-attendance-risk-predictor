import { useState } from 'react'
import { Field, Form } from './ui.jsx'

export default function SemesterForm({ semester, onSave, onCancel }) {
  const [values, setValues] = useState({
    name: semester?.name || '',
    start_date: semester?.start_date || '',
    end_date: semester?.end_date || '',
    exam_weeks: semester?.exam_weeks ?? 2,
  })
  const set = (key) => (e) => setValues({ ...values, [key]: e.target.value })

  return (
    <Form submitLabel={semester ? 'Save semester' : 'Create semester'} onCancel={onCancel}
      onSubmit={() => onSave({ ...values, exam_weeks: Number(values.exam_weeks) })}>
      <div className="grid-2">
        <Field label="Semester name"><input value={values.name} onChange={set('name')} placeholder="Fall 2026" required maxLength={80} /></Field>
        <Field label="Examination weeks" hint="Counted off the end of the semester.">
          <input type="number" min="0" max="8" value={values.exam_weeks} onChange={set('exam_weeks')} required />
        </Field>
        <Field label="Start date"><input type="date" value={values.start_date} onChange={set('start_date')} required /></Field>
        <Field label="End date"><input type="date" value={values.end_date} onChange={set('end_date')} required /></Field>
      </div>
    </Form>
  )
}
