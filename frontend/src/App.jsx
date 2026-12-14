import { Link, NavLink, Route, Routes, useNavigate } from 'react-router'
import RequireAuth from './auth/RequireAuth.jsx'
import AdminGate from './auth/AdminGate.jsx'
import { useAuth } from './auth/context.js'
import AccountLayout from './components/AccountLayout.jsx'
import AddressesPage from './pages/AddressesPage.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import CredentialsPage from './pages/CredentialsPage.jsx'
import HomePage from './pages/HomePage.jsx'
import ProductAdminPage from './pages/ProductAdminPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import './App.css'

export default function App() {
  const { user, endSession } = useAuth()
  const navigate = useNavigate()
  return <>
    <header className="site-header">
      <div className="header-inner">
        <Link className="brand" to="/"><span className="brand-mark" aria-hidden="true">+</span> PlusBar <span>Online</span></Link>
        <nav className="header-nav" aria-label="Navegación principal">
          <NavLink to="/catalogo">Catálogo</NavLink>
          {user ? <>
            <NavLink to="/cuenta">Mi cuenta</NavLink>
            {user.is_admin && <NavLink to="/admin/productos">Administración</NavLink>}
            <button className="button secondary" type="button" onClick={() => {
              endSession('Cerraste sesión.'); navigate('/ingresar', { replace: true })
            }}>Cerrar sesión</button>
          </> : <>
            <NavLink to="/ingresar">Iniciar sesión</NavLink>
            <NavLink to="/registro" className="button primary">Crear cuenta</NavLink>
          </>}
        </nav>
      </div>
    </header>
    <main className="app">
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/catalogo" element={<CatalogPage />} />
        <Route path="/ingresar" element={<CredentialsPage key="login" />} />
        <Route path="/registro" element={<CredentialsPage key="register" register />} />
        <Route element={<AdminGate />}>
          <Route path="/admin/productos" element={<ProductAdminPage />} />
        </Route>
        <Route element={<RequireAuth />}>
          <Route path="/cuenta" element={<AccountLayout />}>
            <Route index element={<ProfilePage />} />
            <Route path="direcciones" element={<AddressesPage />} />
          </Route>
        </Route>
        <Route
          path="*"
          element={
            <>
              <h1>Página no encontrada</h1>
              <Link to="/">Volver al inicio</Link>
            </>
          }
        />
      </Routes>
    </main>
  </>
}
