import { Navigate, Outlet } from 'react-router'
import { useAuth } from './context.js'

export default function RequireAuth() {
  const { user } = useAuth()
  return user ? <Outlet /> : <Navigate to="/ingresar" replace />
}
