import { NavLink, Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth.jsx'
import { Loading } from './components/ui.jsx'
import AuthPage from './pages/AuthPage.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Semesters from './pages/Semesters.jsx'
import SemesterDetail from './pages/SemesterDetail.jsx'
import CourseDetail from './pages/CourseDetail.jsx'
import Reports from './pages/Reports.jsx'
import ModelInfo from './pages/ModelInfo.jsx'
import Profile from './pages/Profile.jsx'

const LINKS = [
  ['/', 'Dashboard'], ['/semesters', 'Semesters'], ['/reports', 'Reports'],
  ['/model', 'About the AI'], ['/profile', 'Profile'],
]

export default function App() {
  const { user, loading, signOut } = useAuth()
  if (loading) return <main className="page"><Loading /></main>

  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<AuthPage mode="login" />} />
        <Route path="/register" element={<AuthPage mode="register" />} />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    )
  }

  return (
    <div className="shell">
      <header className="sidebar">
        <p className="brand"><span aria-hidden="true">✓</span> Attendance Predictor</p>
        <nav>
          {LINKS.map(([to, label]) => <NavLink key={to} to={to} end={to === '/'}>{label}</NavLink>)}
        </nav>
        <div className="who">
          <span>{user.full_name}</span>
          <button className="link" onClick={signOut}>Log out</button>
        </div>
      </header>
      <main className="page">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/semesters" element={<Semesters />} />
          <Route path="/semesters/:id" element={<SemesterDetail />} />
          <Route path="/courses/:id" element={<CourseDetail />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/model" element={<ModelInfo />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}
