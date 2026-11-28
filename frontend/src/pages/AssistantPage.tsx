import { FormEvent, useState } from 'react'
import { api, AssistantSource, ChatTurn } from '../api'

interface ChatEntry extends ChatTurn {
  sources?: AssistantSource[]
}

const SUGGESTIONS = [
  'Volt már hasonló vízszivárgás? Hogyan oldották meg?',
  'Mit ellenőriztek korábban, amikor nem fűtött a radiátor?',
  'Mikor kell sürgősen szerelőt értesíteni?',
]

export default function AssistantPage() {
  const [messages, setMessages] = useState<ChatEntry[]>([])
  const [question, setQuestion] = useState('')
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)

  const ask = async (text: string) => {
    const prompt = text.trim()
    if (!prompt || sending) return

    const history = messages.slice(-8).map(({ role, content }) => ({ role, content }))
    setMessages((current) => [...current, { role: 'user', content: prompt }])
    setQuestion('')
    setError('')
    setSending(true)
    try {
      const reply = await api.askAssistant(prompt, history)
      setMessages((current) => [
        ...current,
        { role: 'assistant', content: reply.answer, sources: reply.sources },
      ])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Nem sikerült választ kérni.')
    } finally {
      setSending(false)
    }
  }

  const submit = (event: FormEvent) => {
    event.preventDefault()
    void ask(question)
  }

  return (
    <section className="card assistant-page">
      <header className="assistant-heading">
        <div>
          <h1>Karbantartási asszisztens</h1>
          <p className="muted">Kérdezz a korábban megoldott hibákról.</p>
        </div>
        {messages.length > 0 && (
          <button type="button" className="assistant-clear" onClick={() => setMessages([])} disabled={sending}>
            Beszélgetés törlése
          </button>
        )}
      </header>
      <p className="assistant-privacy">
        A kérdésed és a felhasznált megoldási jegyzetek a Google Gemini API-n keresztül kerülnek feldolgozásra.
        Ne adj meg személyes vagy érzékeny adatot.
      </p>

      {messages.length === 0 ? (
        <div className="assistant-empty">
          <h2>Miben segíthetek?</h2>
          <div className="assistant-suggestions">
            {SUGGESTIONS.map((suggestion) => (
              <button key={suggestion} type="button" onClick={() => void ask(suggestion)} disabled={sending}>
                {suggestion}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <ol className="assistant-messages" aria-live="polite">
          {messages.map((message, index) => (
            <li className={`assistant-message ${message.role}`} key={`${message.role}-${index}`}>
              <span className="assistant-speaker">{message.role === 'user' ? 'Te' : 'Asszisztens'}</span>
              <p>{message.content}</p>
              {!!message.sources?.length && (
                <div className="assistant-sources">
                  <strong>Felhasznált esetek</strong>
                  {message.sources.map((source) => (
                    <article key={source.ticket_id}>
                      <strong>#{source.ticket_id} · {source.title}</strong>
                      <span>{source.category} · relevancia {Math.round(source.similarity * 100)}%</span>
                      <p>{source.note_text}</p>
                    </article>
                  ))}
                </div>
              )}
            </li>
          ))}
          {sending && <li className="assistant-pending">Válasz készül…</li>}
        </ol>
      )}

      {error && <p className="error" role="alert">{error}</p>}
      <form className="assistant-form" onSubmit={submit}>
        <label>
          Kérdés
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Írd le, miben segíthet az asszisztens…"
            maxLength={2000}
            rows={2}
            required
          />
        </label>
        <button type="submit" disabled={sending || question.trim().length < 3}>
          {sending ? 'Küldés…' : 'Kérdezés'}
        </button>
      </form>
    </section>
  )
}