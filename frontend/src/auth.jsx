import { createContext, useContext, useEffect, useState } from 'react'
import { api, token } from './api.js'

const AuthContext = createContext(null)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(token.get()))

  useEffect(() => {
    if (!token.get()) return
    api.get('/profile').then(setUser).catch(() => token.clear()).finally(() => setLoading(false))
  }, [])

  const signIn = ({ token: value, user: account }) => {
    token.set(value)
    setUser(account)
  }
  const signOut = () => {
    token.clear()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, setUser, signIn, signOut, loading }}>
      {children}
    </AuthContext.Provider>
  )
}
