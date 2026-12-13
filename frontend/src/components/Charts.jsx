import {
  Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ReferenceLine,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { COLORS, date } from '../format.js'

const axis = { stroke: COLORS.grid, tick: { fill: '#5a6278', fontSize: 12 }, tickLine: false }

export function CourseAttendanceChart({ courses }) {
  const data = courses
    .filter((c) => c.attendance.attendance_percentage !== null)
    .map((c) => ({ code: c.code, attendance: c.attendance.attendance_percentage, required: c.required_percentage }))
  if (!data.length) return <p className="muted">The chart appears after you enter attendance.</p>
  const lines = [...new Set(data.map((d) => d.required))]
  return (
    <>
    <p className="note">Dashed line: required attendance ({lines.map((v) => `${v}%`).join(', ')})</p>
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} margin={{ left: -16, right: 8, top: 6 }}>
        <CartesianGrid stroke={COLORS.grid} vertical={false} />
        <XAxis dataKey="code" {...axis} />
        <YAxis domain={[0, 100]} unit="%" {...axis} />
        <Tooltip formatter={(v) => `${v}%`} cursor={{ fill: '#eef0f7' }} />
        <Bar dataKey="attendance" name="Attendance" fill={COLORS.blue} radius={[4, 4, 0, 0]} maxBarSize={36} isAnimationActive={false} />
        {lines.map((value) => (
          <ReferenceLine key={value} y={value} stroke={COLORS.risk} strokeDasharray="5 4" />
        ))}
      </BarChart>
    </ResponsiveContainer>
    </>
  )
}

export function AbsenceChart({ courses }) {
  const data = courses.map((c) => ({ code: c.code, used: c.attendance.absences, allowed: c.attendance.allowed_absences }))
  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} margin={{ left: -24, right: 8, top: 14 }} barGap={2}>
        <CartesianGrid stroke={COLORS.grid} vertical={false} />
        <XAxis dataKey="code" {...axis} />
        <YAxis allowDecimals={false} {...axis} />
        <Tooltip cursor={{ fill: '#eef0f7' }} />
        <Legend iconType="square" wrapperStyle={{ fontSize: 12 }} formatter={(v) => <span style={{ color: COLORS.ink }}>{v}</span>} />
        <Bar dataKey="used" name="Absences so far" fill={COLORS.blue} radius={[4, 4, 0, 0]} maxBarSize={22} isAnimationActive={false} />
        <Bar dataKey="allowed" name="Allowed in semester" fill={COLORS.muted} radius={[4, 4, 0, 0]} maxBarSize={22} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export function TrendChart({ history, required }) {
  const data = history
    .filter((h) => h.attendance_percentage !== null)
    .map((h) => ({ held: h.classes_held, attendance: h.attendance_percentage, when: date(h.recorded_at) }))
  if (data.length < 2) return <p className="muted">Update attendance at least twice to see a trend.</p>
  return (
    <ResponsiveContainer width="100%" height={230}>
      <LineChart data={data} margin={{ left: -16, right: 16, top: 14 }}>
        <CartesianGrid stroke={COLORS.grid} vertical={false} />
        <XAxis dataKey="held" {...axis} tickFormatter={(v) => `${v} held`} />
        <YAxis domain={[0, 100]} unit="%" {...axis} />
        <Tooltip formatter={(v) => `${v}%`} labelFormatter={(v, p) => `${v} classes held (${p?.[0]?.payload.when || ''})`} />
        <ReferenceLine y={required} stroke={COLORS.risk} strokeDasharray="5 4" />
        <Line dataKey="attendance" name="Attendance" stroke={COLORS.blue} strokeWidth={2} dot={{ r: 4 }} isAnimationActive={false} />
      </LineChart>
    </ResponsiveContainer>
  )
}
