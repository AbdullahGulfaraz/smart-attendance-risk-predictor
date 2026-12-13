import { useState } from 'react'
import { DAYS } from '../format.js'
import { Field, Form } from './ui.jsx'

export default function CourseForm({ course, onSave, onCancel }) {
  const [values, setValues] = useState({
    name: course?.name || '',
    code: course?.code || '',
    credit_hours: course?.credit_hours || 3,
    required_percentage: course?.required_percentage || 75,
  })
  const [weekdays, setWeekdays] = useState(course?.weekdays || [])
  const set = (key) => (e) => setValues({ ...values, [key]: e.target.value })
  const toggle = (day) =>
    setWeekdays(weekdays.includes(day) ? weekdays.filter((d) => d !== day) : [...weekdays, day])

  return (
    <Form
      submitLabel={course ? 'Save course' : 'Add course'}
      onCancel={onCancel}
      onSubmit={() => onSave({
        ...values,
        credit_hours: Number(values.credit_hours),
        required_percentage: Number(values.required_percentage),
        weekdays,
      })}
    >
      <div className="grid-2">
        <Field label="Course name"><input value={values.name} onChange={set('name')} required maxLength={100} /></Field>
        <Field label="Course code"><input value={values.code} onChange={set('code')} required maxLength={20} /></Field>
        <Field label="Credit hours"><input type="number" min="1" max="6" value={values.credit_hours} onChange={set('credit_hours')} required /></Field>
        <Field label="Required attendance (%)"><input type="number" min="60" max="90" value={values.required_percentage} onChange={set('required_percentage')} required /></Field>
      </div>
      <fieldset className="days">
        <legend>Class days (one class on each selected day)</legend>
        {DAYS.map((label, day) => (
          <label key={label} className={weekdays.includes(day) ? 'on' : ''}>
            <input type="checkbox" checked={weekdays.includes(day)} onChange={() => toggle(day)} />
            {label}
          </label>
        ))}
      </fieldset>
    </Form>
  )
}
