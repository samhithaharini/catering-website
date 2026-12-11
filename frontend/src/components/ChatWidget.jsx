import { useEffect, useRef, useState } from 'react'

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '')

const starterPrompts = [
  'Daily menu & prices',
  'Veg & Non-Veg full meals',
  'Event catering',
  'Owner contact',
]

const initialMessages = [
  {
    id: 'welcome',
    role: 'assistant',
    content:
      'Hello! I am the Sri Amuthan Catering assistant. Ask me about our daily menu prices, Veg & Non-Veg full meals, event catering, or how to reach owner N Vishakan.',
    actions: [
      { label: 'View full menu', href: '/menus' },
      { label: 'Request a quote', href: '/quote' },
    ],
  },
]

export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState(initialMessages)
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const listRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    if (!open) return undefined
    inputRef.current?.focus()
    const onKeyDown = (event) => {
      if (event.key === 'Escape') setOpen(false)
    }
    document.addEventListener('keydown', onKeyDown)
    return () => document.removeEventListener('keydown', onKeyDown)
  }, [open])

  useEffect(() => {
    if (open && listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight
    }
  }, [messages, sending, open])

  async function sendMessage(rawText) {
    const text = rawText.trim()
    if (!text || sending) return

    const history = messages
      .filter((item) => item.id !== 'welcome')
      .slice(-10)
      .map(({ role, content }) => ({ role, content: content.slice(0, 1500) }))
    const encoder = new TextEncoder()
    while (encoder.encode(JSON.stringify({ message: text, history })).length > 16_384) history.shift()

    const userMessage = { id: `u-${Date.now()}`, role: 'user', content: text }
    setMessages((current) => [...current, userMessage])
    setInput('')
    setError('')
    setSending(true)

    try {
      const response = await fetch(`${apiBaseUrl}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, history }),
      })
      const rawResponse = await response.text()
      let data = null
      if (rawResponse) {
        try {
          data = JSON.parse(rawResponse)
        } catch {
          data = null
        }
      }
      if (!response.ok) {
        throw new Error(
          data?.error
          || data?.detail
          || 'The assistant is unavailable. Please try again.',
        )
      }
      if (!data?.reply) {
        throw new Error('Received an empty response from the assistant.')
      }
      setMessages((current) => [
        ...current,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          content: data.reply,
          actions: Array.isArray(data.actions)
            ? data.actions.filter((action) => typeof action?.label === 'string' && typeof action.href === 'string'
              && (/^\/(?!\/)[a-z0-9/#-]*$/i.test(action.href) || /^tel:\+?[0-9]+$/.test(action.href)))
            : [],
        },
      ])
    } catch (err) {
      setError(
        err instanceof TypeError
          ? 'The assistant is unavailable. Please try again.'
          : err.message,
      )
    } finally {
      setSending(false)
    }
  }

  function handleSubmit(event) {
    event.preventDefault()
    sendMessage(input)
  }

  return (
    <div className="chat-widget">
      {open && (
        <section
          className="chat-panel"
          id="catering-chat-panel"
          role="dialog"
          aria-modal="false"
          aria-label="Sri Amuthan Catering AI Assistant"
        >
          <header className="chat-panel__head">
            <div>
              <p className="chat-panel__title">Sri Amuthan Assistant</p>
              <p className="chat-panel__sub">Ask about menus, prices &amp; bookings</p>
            </div>
            <button
              className="chat-panel__close"
              type="button"
              aria-label="Close chat assistant"
              onClick={() => setOpen(false)}
            >
              ×
            </button>
          </header>

          <div className="chat-messages" ref={listRef}>
            {messages.map((item) => (
              <div className={`chat-bubble chat-bubble--${item.role}`} key={item.id}>
                <p className="chat-bubble__text">{item.content}</p>
                {item.actions && item.actions.length > 0 && (
                  <div className="chat-bubble__actions">
                    {item.actions.map((action) => (
                      <a
                        className="chat-action-link"
                        href={action.href}
                        key={`${item.id}-${action.href}`}
                        onClick={() => {
                          if (!action.href.startsWith('tel:')) setOpen(false)
                        }}
                      >
                        {action.label}
                      </a>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {sending && (
              <div className="chat-bubble chat-bubble--assistant chat-bubble--typing" aria-live="polite">
                <p className="chat-bubble__text">Typing…</p>
              </div>
            )}
          </div>

          <div className="chat-suggestions" aria-label="Suggested questions">
            {starterPrompts.map((prompt) => (
              <button
                className="chat-chip"
                type="button"
                key={prompt}
                disabled={sending}
                onClick={() => sendMessage(prompt)}
              >
                {prompt}
              </button>
            ))}
          </div>

          {error && <p className="chat-error" role="alert">{error}</p>}

          <form className="chat-form" onSubmit={handleSubmit}>
            <label className="visually-hidden" htmlFor="chat-query-input">Ask a question</label>
            <input
              ref={inputRef}
              id="chat-query-input"
              className="chat-input"
              type="text"
              maxLength={1000}
              placeholder="Ask about menu, rates, events…"
              value={input}
              disabled={sending}
              onChange={(event) => setInput(event.target.value)}
            />
            <button className="btn btn-amutham chat-send" type="submit" disabled={sending || !input.trim()}>
              Send
            </button>
          </form>
        </section>
      )}

      <button
        className="chat-launcher"
        type="button"
        aria-expanded={open}
        aria-controls="catering-chat-panel"
        aria-label={open ? 'Close Sri Amuthan Catering assistant' : 'Open Sri Amuthan Catering assistant'}
        onClick={() => setOpen((value) => !value)}
      >
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z" />
        </svg>
        <span>{open ? 'Close' : 'Ask Us'}</span>
      </button>
    </div>
  )
}
