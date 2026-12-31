import { useState } from 'react'
import Login from './Login'
import Dashboard from './Dashboard'

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') ?? '')
  const save = (t: string) => { localStorage.setItem('token', t); setToken(t) }
  return token ? <Dashboard token={token} logout={() => save('')} /> : <Login onLogin={save} />
}