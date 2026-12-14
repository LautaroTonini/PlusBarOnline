import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, request } from '../api/client.js'
import { AuthContext } from './context.js'

const expired = 'Tu sesión venció. Volvé a iniciar sesión.'

export default function AuthProvider({ children }) {
  const active = useRef(null)
  const [session, setSession] = useState(null)
  const [notice, setNotice] = useState('')

  const endSession = useCallback((message = '') => {
    active.current = null
    setSession(null)
    setNotice(message)
  }, [])

  const signIn = useCallback(async (credentials) => {
    const { access_token: token, expires_in: duration } = await request('/api/v1/auth/login', {
      method: 'POST', data: credentials,
    })
    const expiresAt = Date.now() + duration * 1000
    const user = await request('/api/v1/auth/me', { token })
    active.current = { token, expiresAt }
    setSession({ expiresAt, user })
    setNotice('')
  }, [])

  const authenticatedRequest = useCallback(async (path, options) => {
    const current = active.current
    if (!current || current.expiresAt <= Date.now()) {
      if (current) endSession(expired)
      throw new ApiError(401, expired)
    }
    try {
      const result = await request(path, { ...options, token: current.token })
      if (active.current !== current) throw new ApiError(401, expired)
      return result
    } catch (error) {
      if (error.status === 401 && active.current === current) endSession(expired)
      throw error
    }
  }, [endSession])

  const expiresAt = session?.expiresAt
  useEffect(() => {
    if (!expiresAt) return
    const timeout = window.setTimeout(() => endSession(expired), Math.max(0, expiresAt - Date.now()))
    return () => window.clearTimeout(timeout)
  }, [expiresAt, endSession])

  function updateUser(user) {
    setSession((previous) => previous && { ...previous, user })
  }

  return <AuthContext.Provider value={{ user: session?.user, notice, signIn, endSession, authenticatedRequest, updateUser }}>
    {children}
  </AuthContext.Provider>
}
