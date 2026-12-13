import { Link, Route, Routes } from 'react-router'
import HomePage from './pages/HomePage.jsx'
import './App.css'

export default function App() {
  return (
    <main className="app">
      <Routes>
        <Route path="/" element={<HomePage />} />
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
  )
}
