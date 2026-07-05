import { FormEvent, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('lako1@demo.local')
  const [password, setPassword] = useState('demo1234')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email, password)
      navigate('/')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Bejelentkezés sikertelen.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card narrow">
      <div className="auth-card">
        <div>
          <h1>Üzemeltetési jegykezelés</h1>
          <p className="muted">A PoC bemutatója lakóparkok és társasházak karbantartási folyamatainak kezelésére.</p>
        </div>
        <form onSubmit={onSubmit}>
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label>
            Jelszó
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </label>
          {error && <p className="error">{error}</p>}
          <button type="submit" disabled={loading}>
            {loading ? 'Belépés...' : 'Belépés'}
          </button>
        </form>
        <p className="muted">Demo hozzáférés: lako1@demo.local, szerelo1@demo.local vagy admin@demo.local — jelszó: demo1234</p>
      </div>
    </div>
  )
}
