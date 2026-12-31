import { useState } from 'react'

export default function Login({ onLogin }: { onLogin: (t: string) => void }) {
  const [mode, setMode] = useState<'login' | 'signup'>('login')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  async function submit() {
    setError('')
    const r = await fetch(`/api/${mode}`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }) })
    const d = await r.json().catch(() => ({}))
    if (r.ok) onLogin(d.token)
    else setError(typeof d.detail === 'string' ? d.detail : 'Username: 3+ letters or numbers. Password: 8+ characters.')
  }

  return (
    <div className="login card">
      <h1>Agent Forecast Evaluator</h1>
      <p className="note">Measure which AI agent forecasts best.</p>
      <input placeholder="Username" value={username} onChange={e => setUsername(e.target.value)} />
      <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} />
      <button onClick={submit}>{mode === 'login' ? 'Log in' : 'Sign up'}</button>
      <p>{error}</p>
      <button className="link" onClick={() => setMode(mode === 'login' ? 'signup' : 'login')}>
        {mode === 'login' ? 'New here? Create an account' : 'Have an account? Log in'}
      </button>
    </div>
  )
}