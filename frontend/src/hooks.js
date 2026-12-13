import { useCallback, useEffect, useState } from 'react'
import { api } from './api.js'

/** Load JSON from the API. `path` may be null while it is not known yet. */
export function useApi(path) {
  const [state, setState] = useState({ path: null, data: null, error: '' })

  const reload = useCallback(async () => {
    if (!path) return
    try {
      const data = await api.get(path)
      setState({ path, data, error: '' })
    } catch (error) {
      setState({ path, data: null, error: error.message })
    }
  }, [path])

  useEffect(() => { reload() }, [reload])

  const current = state.path === path
  return {
    data: current ? state.data : null,
    error: current ? state.error : '',
    loading: Boolean(path) && !current,
    reload,
  }
}

/** The semester picked in the sidebar pages, remembered for this tab. */
export function useSemesterChoice() {
  const { data: semesters, error, loading } = useApi('/semesters')
  const [chosen, setChosen] = useState(() => Number(sessionStorage.getItem('sarp_semester')) || null)

  const today = new Date().toISOString().slice(0, 10)
  const fallback = semesters?.find((s) => s.start_date <= today && today <= s.end_date) || semesters?.[0]
  const selected = semesters?.find((s) => s.id === chosen) || fallback

  const choose = (id) => {
    sessionStorage.setItem('sarp_semester', id)
    setChosen(id)
  }
  return { semesters, selected, choose, error, loading }
}
