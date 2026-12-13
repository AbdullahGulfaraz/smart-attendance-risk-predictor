import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import RegisterStrip from '../components/RegisterStrip.jsx'
import { Field, Form } from '../components/ui.jsx'

const SAMPLE = { attended: 19, absences: 3, remaining_classes: 10, can_miss: 5, status: 'on_track' }

export default function AuthPage({ mode }) {
  const register = mode === 'register'
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const [values, setValues] = useState({ full_name: '', registration_no: '', email: '', password: '' })
  const set = (key) => (e) => setValues({ ...values, [key]: e.target.value })

  async function submit() {
    signIn(await api.post(`/auth/${mode}`, values))
    navigate('/')
  }

  return (
    <div className="auth">
      <section className="auth-intro">
        <p className="brand"><span aria-hidden="true">✓</span> Smart Attendance Risk Predictor</p>
        <h1>Know how many classes you can still miss.</h1>
        <p>Enter two numbers per course. Get your exact position and an AI forecast of how the semester will end.</p>
        <div className="sample">
          <RegisterStrip a={SAMPLE} legend />
        </div>
      </section>
      <section className="auth-form">
        <h2>{register ? 'Create your account' : 'Log in'}</h2>
        <Form key={mode} onSubmit={submit} submitLabel={register ? 'Create account' : 'Log in'}>
          {register && (
            <>
              <Field label="Full name"><input value={values.full_name} onChange={set('full_name')} autoComplete="name" required /></Field>
              <Field label="Registration number (optional)"><input value={values.registration_no} onChange={set('registration_no')} /></Field>
            </>
          )}
          <Field label="Email"><input type="email" value={values.email} onChange={set('email')} autoComplete="email" required /></Field>
          <Field label="Password" hint={register ? 'At least 8 characters, with a letter and a number.' : ''}>
            <input type="password" value={values.password} onChange={set('password')} minLength={register ? 8 : undefined}
              autoComplete={register ? 'new-password' : 'current-password'} required />
          </Field>
        </Form>
        <p>
          {register
            ? <>Already registered? <Link to="/login">Log in</Link></>
            : <>New here? <Link to="/register">Create an account</Link></>}
        </p>
      </section>
    </div>
  )
}
