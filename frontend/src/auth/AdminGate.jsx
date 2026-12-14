import { Link, Navigate, Outlet } from 'react-router'
import { useAuth } from './context.js'

export default function AdminGate() {
  const { user } = useAuth()
  if (!user) return <Navigate to="/ingresar" replace />
  if (!user.is_admin) return <section className="panel">
    <h1>Acceso restringido</h1>
    <p>Esta sección requiere una cuenta administradora.</p>
    <Link className="button secondary" to="/cuenta">Volver a mi cuenta</Link>
  </section>
  return <Outlet />
}
