import { Link, NavLink, Outlet, Route, Routes, useNavigate } from 'react-router'
import AdminGate from './auth/AdminGate.jsx'
import RequireAuth from './auth/RequireAuth.jsx'
import { useAuth } from './auth/context.js'
import AccountLayout from './components/AccountLayout.jsx'
import CatalogActions from './components/CatalogActions.jsx'
import ChatAssistant from './components/ChatAssistant.jsx'
import AddressesPage from './pages/AddressesPage.jsx'
import CartPage from './pages/CartPage.jsx'
import CatalogPage from './pages/CatalogPage.jsx'
import CredentialsPage from './pages/CredentialsPage.jsx'
import HomePage from './pages/HomePage.jsx'
import OrderAdminPage from './pages/OrderAdminPage.jsx'
import OrdersPage from './pages/OrdersPage.jsx'
import ProductAdminPage from './pages/ProductAdminPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import './App.css'

function AdminNavigation() {
  return <>
    <nav className="admin-navigation actions" aria-label="Secciones de administración">
      <NavLink className="button secondary" to="/admin/productos">Productos</NavLink>
      <NavLink className="button secondary" to="/admin/pedidos">Pedidos</NavLink>
    </nav>
    <Outlet />
  </>
}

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
            <NavLink to="/carrito">Carrito</NavLink>
            <NavLink to="/pedidos">Mis pedidos</NavLink>
            {user.is_admin && <NavLink to="/admin/productos">Administración</NavLink>}
            <NavLink to="/cuenta">Mi cuenta</NavLink>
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
        <Route path="/catalogo" element={<CatalogPage renderProductAction={(product) => <CatalogActions product={product} />} />} />
        <Route path="/ingresar" element={<CredentialsPage key="login" />} />
        <Route path="/registro" element={<CredentialsPage key="register" register />} />
        <Route element={<RequireAuth />}>
          <Route path="/carrito" element={<CartPage />} />
          <Route path="/pedidos" element={<OrdersPage />} />
          <Route path="/cuenta" element={<AccountLayout />}>
            <Route index element={<ProfilePage />} />
            <Route path="direcciones" element={<AddressesPage />} />
          </Route>
        </Route>
        <Route element={<AdminGate />}>
          <Route element={<AdminNavigation />}>
            <Route path="/admin/productos" element={<ProductAdminPage />} />
            <Route path="/admin/pedidos" element={<OrderAdminPage />} />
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
    <ChatAssistant />
  </>
}
