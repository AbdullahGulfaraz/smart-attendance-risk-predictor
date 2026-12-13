import { useState } from 'react'
import { api, token } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Field, Form } from '../components/ui.jsx'

export default function Profile() {
  const { user, setUser, signOut } = useAuth()
  const [profile, setProfile] = useState({ full_name: user.full_name, registration_no: user.registration_no })
  const [passwords, setPasswords] = useState({ current_password: '', new_password: '' })
  const [confirm, setConfirm] = useState('')
  const [message, setMessage] = useState('')

  return (
    <>
      <h1>Profile</h1>
      {message && <p className="saved" role="status">{message}</p>}
      <section className="card">
        <h2>Your details</h2>
        <p className="muted">{user.email}</p>
        <Form submitLabel="Save details" onSubmit={async () => {
          setUser(await api.put('/profile', profile))
          setMessage('Details saved.')
        }}>
          <div className="grid-2">
            <Field label="Full name"><input value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} required /></Field>
            <Field label="Registration number"><input value={profile.registration_no} onChange={(e) => setProfile({ ...profile, registration_no: e.target.value })} /></Field>
          </div>
        </Form>
      </section>
      <section className="card">
        <h2>Change password</h2>
        <Form submitLabel="Change password" onSubmit={async () => {
          const result = await api.put('/profile/password', passwords)
          token.set(result.token)
          setPasswords({ current_password: '', new_password: '' })
          setMessage('Password changed.')
        }}>
          <div className="grid-2">
            <Field label="Current password"><input type="password" autoComplete="current-password" value={passwords.current_password} onChange={(e) => setPasswords({ ...passwords, current_password: e.target.value })} required /></Field>
            <Field label="New password"><input type="password" autoComplete="new-password" minLength={8} value={passwords.new_password} onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })} required /></Field>
          </div>
        </Form>
      </section>
      <section className="card">
        <h2>Delete account</h2>
        <p className="muted">Permanently removes your account, semesters, courses, attendance and predictions.</p>
        <Form submitLabel="Delete my account" className="destructive" onSubmit={async () => {
          if (!window.confirm('Delete your account and all data?')) return
          await api.del('/profile', { password: confirm })
          signOut()
        }}>
          <Field label="Password"><input type="password" value={confirm} onChange={(e) => setConfirm(e.target.value)} required /></Field>
        </Form>
      </section>
    </>
  )
}
