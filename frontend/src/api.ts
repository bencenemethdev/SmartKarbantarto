const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface User {
  id: number
  email: string
  name: string
  role: string
}

export interface SimilarCase {
  ticket_id: number
  title: string
  note_text: string
  similarity: number
}

export interface Ticket {
  id: number
  reporter_id: number
  title: string
  description: string
  location: string
  category: string
  priority: string
  status: string
  assigned_to: number | null
  ai_metadata: Record<string, unknown> | null
  similar_cases: SimilarCase[]
  created_at: string
  assigned_at: string | null
  resolved_at: string | null
}

export interface TicketFilters {
  status?: string
  category?: string
  priority?: string
}

export interface CountItem {
  name: string
  count: number
}

export interface TechnicianLoad {
  technician_id: number
  name: string
  active_tickets: number
  max_capacity: number
}

export interface MetricsSummary {
  total_tickets: number
  open_tickets: number
  resolved_tickets: number
  by_status: CountItem[]
  by_category: CountItem[]
  technician_load: TechnicianLoad[]
}

export interface AiEvaluation {
  total_cases: number
  category_accuracy: number
  priority_accuracy: number
  fallback_source: string
}

export interface ChatTurn {
  role: 'user' | 'assistant'
  content: string
}

export interface AssistantSource {
  ticket_id: number
  title: string
  category: string
  note_text: string
  similarity: number
}

export interface AssistantReply {
  answer: string
  sources: AssistantSource[]
}

export interface ApiError {
  error: { code: string; message: string; field?: string }
}

function queryString(params: TicketFilters) {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value) query.set(key, value)
  })
  const text = query.toString()
  return text ? `?${text}` : ''
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem('token')
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`${API_URL}/api/v1${path}`, { ...options, headers })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const err = data as ApiError
    throw new Error(err.error?.message || 'Ismeretlen hiba történt.')
  }
  return data as T
}

export const api = {
  login: (email: string, password: string) =>
    request<{ access_token: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
  }),
  me: () => request<User>('/auth/me'),
  listTickets: (filters: TicketFilters = {}) => request<Ticket[]>(`/tickets${queryString(filters)}`),
  getTicket: (id: number) => request<Ticket>(`/tickets/${id}`),
  metricsSummary: () => request<MetricsSummary>('/metrics/summary'),
  aiEvaluation: () => request<AiEvaluation>('/ai/evaluation'),
  askAssistant: (question: string, history: ChatTurn[]) =>
    request<AssistantReply>('/assistant/chat', {
      method: 'POST',
      body: JSON.stringify({ question, history }),
    }),
  createTicket: (payload: { title: string; description: string; location: string }) =>
    request<Ticket>('/tickets', { method: 'POST', body: JSON.stringify(payload) }),
  resolveTicket: (id: number, note_text: string) =>
    request<Ticket>(`/tickets/${id}/resolve`, {
      method: 'POST',
      body: JSON.stringify({ note_text }),
    }),
}
