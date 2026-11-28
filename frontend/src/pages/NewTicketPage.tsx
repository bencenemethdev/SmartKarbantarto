import { FormEvent, useState } from 'react'
import { api } from '../api'

export default function NewTicketPage() {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [location, setLocation] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setMessage('')
    setLoading(true)
    try {
      const ticket = await api.createTicket({ title, description, location })
      setMessage(`Bejelentés rögzítve (#${ticket.id}). Státusz: ${ticket.status}`)
      setTitle('')
      setDescription('')
      setLocation('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Mentés sikertelen.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <div className="auth-card">
        <div>
          <h1>Új hibabejelentés</h1>
          <p className="muted">Rögzíts egy új ügyet, és a rendszer automatikusan kategorizálja és kiosztja azt.</p>
        </div>
        <form onSubmit={onSubmit}>
          <label>
            Cím
            <input value={title} onChange={(e) => setTitle(e.target.value)} required minLength={3} />
          </label>
          <label>
            Leírás
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
              minLength={10}
              rows={5}
            />
          </label>
          <label>
            Helyszín (lakás, szoba vagy közös terület)
            <input value={location} onChange={(e) => setLocation(e.target.value)} placeholder="Például: A/12, konyha" required minLength={2} />
          </label>
          {error && <p className="error">{error}</p>}
          {message && <p className="success">{message}</p>}
          <button type="submit" disabled={loading}>
            {loading ? 'Küldés...' : 'Bejelentés elküldése'}
          </button>
        </form>
      </div>
    </div>
  )
}
