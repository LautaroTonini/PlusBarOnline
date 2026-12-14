import { NavLink, Outlet } from 'react-router'
import { useAuth } from '../auth/context.js'

export default function AccountLayout() {
  const { user } = useAuth()
  return <>
    <div className="account-heading">
      <h1>Mi cuenta</h1>
      <p className="muted">{user.first_name} {user.last_name}</p>
    </div>
    <div className="account-grid">
      <nav className="account-nav" aria-label="Configuración de la cuenta">
        <NavLink to="/cuenta" end>Datos personales</NavLink>
        <NavLink to="/cuenta/direcciones">Mis direcciones</NavLink>
      </nav>
      <Outlet />
    </div>
  </>
}
