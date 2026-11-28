import { FormEvent, useEffect, useState } from 'react'
import { api, AiEvaluation, MetricsSummary, Ticket, TicketFilters } from '../api'
import { useAuth } from '../auth'

const STATUSES = ['', 'NEW', 'ASSIGNED', 'IN_PROGRESS', 'RESOLVED', 'CLOSED']
const CATEGORIES = ['', 'WATER', 'HEATING', 'ELECTRIC', 'COMMON_AREA', 'OTHER']
const PRIORITIES = ['', 'LOW', 'MEDIUM', 'HIGH', 'URGENT']

const STATUS_LABELS: Record<string, string> = {
  NEW: 'Új',
  ASSIGNED: 'Hozzárendelt',
  IN_PROGRESS: 'Folyamatban',
  RESOLVED: 'Megoldott',
  CLOSED: 'Lezárt',
}

const CATEGORY_LABELS: Record<string, string> = {
  WATER: 'Vízkárosodás',
  HEATING: 'Fűtés',
  ELECTRIC: 'Villany',
  COMMON_AREA: 'Közös terület',
  OTHER: 'Egyéb',
}

const PRIORITY_LABELS: Record<string, string> = {
  LOW: 'Alacsony',
  MEDIUM: 'Közepes',
  HIGH: 'Magas',
  URGENT: 'Sürgős',
}

export default function TicketsPage() {
  const { user } = useAuth()
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [selected, setSelected] = useState<Ticket | null>(null)
  const [filters, setFilters] = useState<TicketFilters>({})
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null)
  const [aiEvaluation, setAiEvaluation] = useState<AiEvaluation | null>(null)
  const [note, setNote] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const [ticketData, aiData] = await Promise.all([
        api.listTickets(filters),
        api.aiEvaluation().catch(() => null),
      ])
      setTickets(ticketData)
      setAiEvaluation(aiData)
      setMetrics(user?.role === 'ADMIN' ? await api.metricsSummary() : null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Betöltés sikertelen.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [filters.status, filters.category, filters.priority, user?.role])

  const updateFilter = (key: keyof TicketFilters, value: string) => {
    setSelected(null)
    setFilters((current) => ({ ...current, [key]: value || undefined }))
  }

  const openTicket = async (id: number) => {
    setError('')
    setMessage('')
    try {
      setSelected(await api.getTicket(id))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Jegy betöltése sikertelen.')
    }
  }

  const resolve = async (e: FormEvent) => {
    e.preventDefault()
    if (!selected) return
    setError('')
    setMessage('')
    try {
      await api.resolveTicket(selected.id, note)
      setMessage('Jegy sikeresen lezárva.')
      setNote('')
      setSelected(null)
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Lezárás sikertelen.')
    }
  }

  if (loading) return <p>Betöltés...</p>

  return (
    <div className="dashboard">
      <section className="toolbar">
        <div>
          <h1>Jegyek</h1>
          <p className="muted">
            {user?.role === 'TECHNICIAN'
              ? 'Hozzá rendelt munkák és megoldási javaslatok.'
              : user?.role === 'ADMIN'
                ? 'Teljes PoC-áttekintés, szűrés és szerelői terhelés.'
                : 'Saját bejelentéseid állapota és részletei.'}
          </p>
        </div>
        {aiEvaluation && (
          <div className="ai-score">
            <span>AI-fallback mérése</span>
            <strong>{Math.round(aiEvaluation.category_accuracy * 100)}%</strong>
            <small>{aiEvaluation.total_cases} minta, forrás: {aiEvaluation.fallback_source}</small>
          </div>
        )}
      </section>

      {metrics && (
        <section className="metrics">
          <article>
            <span>Összes jegy</span>
            <strong>{metrics.total_tickets}</strong>
          </article>
          <article>
            <span>Nyitott</span>
            <strong>{metrics.open_tickets}</strong>
          </article>
          <article>
            <span>Megoldott</span>
            <strong>{metrics.resolved_tickets}</strong>
          </article>
          <article>
            <span>Szerelők</span>
            <strong>{metrics.technician_load.length}</strong>
          </article>
        </section>
      )}

      <section className="filters">
        <label>
          Statusz
          <select value={filters.status || ''} onChange={(event) => updateFilter('status', event.target.value)}>
            {STATUSES.map((item) => (
              <option key={item || 'ALL'} value={item}>{item ? STATUS_LABELS[item] || item : 'Mind'}</option>
            ))}
          </select>
        </label>
        <label>
          Kategoria
          <select value={filters.category || ''} onChange={(event) => updateFilter('category', event.target.value)}>
            {CATEGORIES.map((item) => (
              <option key={item || 'ALL'} value={item}>{item ? CATEGORY_LABELS[item] || item : 'Mind'}</option>
            ))}
          </select>
        </label>
        <label>
          Prioritas
          <select value={filters.priority || ''} onChange={(event) => updateFilter('priority', event.target.value)}>
            {PRIORITIES.map((item) => (
              <option key={item || 'ALL'} value={item}>{item ? PRIORITY_LABELS[item] || item : 'Mind'}</option>
            ))}
          </select>
        </label>
      </section>

      {metrics && (
        <section className="load-panel">
          <h2>Szerelői terhelés</h2>
          <div className="load-grid">
            {metrics.technician_load.map((item) => (
              <article key={item.technician_id}>
                <strong>{item.name}</strong>
                <span>{item.active_tickets} / {item.max_capacity} aktív jegy</span>
                <progress value={item.active_tickets} max={item.max_capacity} />
              </article>
            ))}
          </div>
        </section>
      )}

      <div className="grid">
        <div className="card">
          {tickets.length === 0 ? (
            <div className="empty-state">Még nincs jegy a megadott szűrőkkel.</div>
          ) : (
            <ul className="ticket-list">
              {tickets.map((ticket) => (
                <li key={ticket.id}>
                  <button type="button" onClick={() => openTicket(ticket.id)}>
                    <strong>#{ticket.id}</strong> {ticket.title}
                    <span className={`badge ${ticket.status.toLowerCase()}`}>{STATUS_LABELS[ticket.status] || ticket.status}</span>
                    <span className="ticket-meta">{CATEGORY_LABELS[ticket.category] || ticket.category} · {PRIORITY_LABELS[ticket.priority] || ticket.priority}</span>
                    <span className="ticket-location">Helyszín: {ticket.location || 'Nincs megadva'}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        {selected && (
          <div className="card">
            <h2>#{selected.id} - {selected.title}</h2>
            <p><strong>Helyszín:</strong> {selected.location || 'Nincs megadva'}</p>
            <p>{selected.description}</p>
            <p>
              <strong>Kategória:</strong> {CATEGORY_LABELS[selected.category] || selected.category} | <strong>Prioritás:</strong> {PRIORITY_LABELS[selected.priority] || selected.priority}
            </p>
            <p>
              <strong>AI-forrás:</strong> {String(selected.ai_metadata?.source || 'nincs adat')} |{' '}
              <strong>megbízhatóság:</strong> {String(selected.ai_metadata?.confidence || 'nincs adat')}
            </p>
            {selected.similar_cases.length > 0 && (
              <div className="similar">
                <h3>Hasonló korábbi esetek</h3>
                {selected.similar_cases.map((item) => (
                  <article key={item.ticket_id}>
                    <strong>#{item.ticket_id} {item.title}</strong>
                    <p>{item.note_text}</p>
                  </article>
                ))}
              </div>
            )}
            {selected.status !== 'RESOLVED' && user?.role === 'TECHNICIAN' && (
              <form onSubmit={resolve}>
                <label>
                  Megoldási jegyzet
                  <textarea value={note} onChange={(e) => setNote(e.target.value)} minLength={20} rows={4} required />
                </label>
                {error && <p className="error">{error}</p>}
                {message && <p className="success">{message}</p>}
                <button type="submit">Jegy lezárása</button>
              </form>
            )}
          </div>
        )}
      </div>

      {error && <p className="error">{error}</p>}
      {message && <p className="success">{message}</p>}
    </div>
  )
}
