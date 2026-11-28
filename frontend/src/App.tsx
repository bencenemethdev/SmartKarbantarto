import { Link, Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth'
import AssistantPage from './pages/AssistantPage'
import LoginPage from './pages/LoginPage'
import NewTicketPage from './pages/NewTicketPage'
import TicketsPage from './pages/TicketsPage'

function Protected({ children, roles }: { children: React.ReactNode; roles?: string[] }) {
  const { user, loading } = useAuth()
  if (loading) return <p>Betöltés...</p>
  if (!user) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />
  return <>{children}</>
}

export default function App() {
  const { user, logout } = useAuth()

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <div className="brand-mark">SK</div>
          <div>
            <strong>SmartKarbantartó</strong>
            <div className="brand-subtitle">AI-alapú jegykezelési platform</div>
          </div>
        </div>
        <nav className="top-nav">
          {user ? (
            <>
              {user && <span className="role-chip">{user.name}</span>}
              <Link to="/">Jegyek</Link>
              <Link to="/assistant">Asszisztens</Link>
              {(user.role === 'REPORTER' || user.role === 'ADMIN') && <Link to="/new">Új bejelentés</Link>}
              <button type="button" onClick={logout}>
                Kilépés
              </button>
            </>
          ) : (
            <Link to="/login">Bejelentkezés</Link>
          )}
        </nav>
      </header>
      <main className="page-shell">
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/assistant"
            element={
              <Protected>
                <AssistantPage />
              </Protected>
            }
          />
          <Route
            path="/"
            element={
              <Protected>
                <TicketsPage />
              </Protected>
            }
          />
          <Route
            path="/new"
            element={
              <Protected roles={['REPORTER', 'ADMIN']}>
                <NewTicketPage />
              </Protected>
            }
          />
        </Routes>
      </main>
    </div>
  )
}
