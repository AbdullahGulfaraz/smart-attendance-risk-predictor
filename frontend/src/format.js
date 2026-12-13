export const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

export const percent = (value) => (value === null || value === undefined ? '–' : `${Number(value.toFixed(1))}%`)

export const date = (iso) =>
  new Date(iso.length === 10 ? `${iso}T00:00:00` : iso).toLocaleDateString('en-GB', {
    day: 'numeric', month: 'short', year: 'numeric',
  })

export const plural = (count, word, many) => `${count} ${count === 1 ? word : many || `${word}es`}`

export const COLORS = {
  blue: '#2f4bd8', ink: '#1b2540', muted: '#a9b0c0', grid: '#e4e7ee',
  safe: '#0b7a53', careful: '#9a6700', risk: '#c0362c',
}

/** Plain-language verdict from the exact arithmetic (not the AI). */
export function verdict(a) {
  switch (a.status) {
    case 'no_data':
      return { tone: 'none', title: 'No attendance entered yet', text: 'Enter classes held and absences to see your position.' }
    case 'cannot_recover':
      return {
        tone: 'risk', title: `${a.required_percentage}% is out of reach`,
        text: `Even attending every remaining class, the best you can finish with is ${percent(a.best_possible_percentage)}. Talk to your instructor.`,
      }
    case 'below_requirement':
      return {
        tone: 'risk', title: 'Below the requirement',
        text: a.classes_to_recover !== null && a.classes_to_recover <= a.remaining_classes
          ? `Attend the next ${plural(a.classes_to_recover, 'class')} in a row to get back to ${a.required_percentage}%.`
          : `You can still finish at ${a.required_percentage}% by the end of semester, but not sooner.`,
      }
    case 'no_misses_left':
      return { tone: 'careful', title: 'No absences left', text: `Attend all ${plural(a.remaining_classes, 'remaining class')}.` }
    default:
      return {
        tone: 'safe',
        title: a.remaining_classes ? `You can miss ${plural(a.can_miss, 'more class')}` : 'Requirement met',
        text: a.remaining_classes
          ? `Out of ${plural(a.remaining_classes, 'remaining class')}, and still finish at ${a.required_percentage}% or more.`
          : `The semester's classes are complete at ${percent(a.attendance_percentage)}.`,
      }
  }
}
