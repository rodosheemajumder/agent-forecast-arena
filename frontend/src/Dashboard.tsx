import { useEffect, useState } from 'react'
import type { ReactElement } from 'react'
import { ResponsiveContainer, BarChart, Bar, PieChart, Pie, LineChart, Line, XAxis, YAxis, Tooltip, Legend } from 'recharts'

type Stats = {
  questions: number; documents: number; interval: number[] | null
  agents: { agent: string; count: number; brier: number; accuracy: number }[]
  buckets: { bucket: number; count: number; actual: number }[]
  topics: { topic: string; brier: number }[]
}
type Result = { probability: number; evidence: string; yes?: string; no?: string }

function Card({ title, note, children }: { title: string; note: string; children: ReactElement }) {
  return <section className="card"><h3>{title}</h3><p className="note">{note}</p>
    <ResponsiveContainer width="100%" height={240}>{children}</ResponsiveContainer></section>
}

export default function Dashboard({ token, logout }: { token: string; logout: () => void }) {
  const [source, setSource] = useState('synthetic')
  const [s, setS] = useState<Stats>()
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<Result>()
  const [status, setStatus] = useState('')

  useEffect(() => {
    setS(undefined)
    fetch(`/api/stats?source=${source}`, { headers: { Authorization: token } }).then(r => {
      if (r.status === 401) logout()
      else if (r.ok) r.json().then(setS)
      else setStatus('Could not load data')
    })
  }, [source, token])

  async function ask() {
    setStatus('Agents are thinking…'); setResult(undefined)
    const r = await fetch('/api/ask', { method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: token },
      body: JSON.stringify({ question }) })
    if (r.ok) { setResult(await r.json()); setStatus('') }
    else setStatus('Request failed. Use 10+ characters and check the server.')
  }

  const total = s?.agents.reduce((n, a) => n + a.count, 0) ?? 0
  const right = Math.round(s?.agents.reduce((n, a) => n + a.count * a.accuracy, 0) ?? 0)
  const best = s && [...s.agents].sort((a, b) => a.brier - b.brier)[0]
  const calib = s?.buckets.map(b => ({ range: `${b.bucket * 20}-${b.bucket * 20 + 20}%`, count: b.count,
    actual: Math.round(b.actual * 100), ideal: b.bucket * 20 + 10 })) ?? []
  const gap = calib.length ? calib.reduce((n, b) => n + Math.abs(b.actual - b.ideal) * b.count, 0) / total : 0
  const clear = s?.interval && (s.interval[0] > 0 || s.interval[1] < 0)

  return (
    <main>
      <header><h1>Agent Forecast Evaluator</h1><button onClick={logout}>Log out</button></header>
      <select value={source} onChange={e => setSource(e.target.value)}>
        <option value="synthetic">Synthetic data (demo only)</option>
        <option value="manifold">Real Manifold questions</option>
      </select>
      <div className="layout">
        <aside className="card">
          <h3>Ask the agents</h3>
          <textarea rows={4} placeholder="Type a yes/no question" value={question} onChange={e => setQuestion(e.target.value)} />
          <button onClick={ask}>Forecast</button>
          <p>{status}</p>
          {result && <div className="text">
            <div className="big">{Math.round(result.probability * 100)}% yes</div>
            <b>Evidence</b><p>{result.evidence || 'No evidence found'}</p>
            <b>Case for yes</b><p>{result.yes}</p><b>Case for no</b><p>{result.no}</p>
          </div>}
        </aside>
        {!s ? <p>Loading…</p> : total === 0 ? <p className="card">No predictions yet. Run the import, enqueue and worker steps.</p> : <div>
          <div className="grid">
            <div className="card">Questions<div className="big">{s.questions.toLocaleString()}</div></div>
            <div className="card">Predictions<div className="big">{total.toLocaleString()}</div></div>
          </div>
          <div className="grid">
            <Card title="Agent error" note="Brier score: average squared mistake. Lower is better.">
              <BarChart data={s.agents}><XAxis dataKey="agent" /><YAxis /><Tooltip /><Bar dataKey="brier" fill="#818cf8" /></BarChart></Card>
            <Card title="Right vs wrong" note="A forecast of 50% or more counts as yes.">
              <PieChart><Pie dataKey="value" innerRadius={55} outerRadius={90} data={[
                { name: 'Right', value: right, fill: '#34d399' }, { name: 'Wrong', value: total - right, fill: '#fb7185' }]} /><Tooltip /><Legend /></PieChart></Card>
            <Card title="Confidence histogram" note="How many forecasts fall in each range.">
              <BarChart data={calib} barCategoryGap={1}><XAxis dataKey="range" /><YAxis /><Tooltip /><Bar dataKey="count" fill="#38bdf8" /></BarChart></Card>
            <Card title="Calibration" note="Of events given 70%, about 70% should happen.">
              <LineChart data={calib}><XAxis dataKey="range" /><YAxis domain={[0, 100]} /><Tooltip /><Legend />
                <Line dataKey="actual" stroke="#fbbf24" /><Line dataKey="ideal" stroke="#94a3b8" strokeDasharray="4 4" /></LineChart></Card>
          </div>
          <section className="card">
            <h3>Insights</h3>
            <ul>
              <li>Lowest error: <b>{best?.agent}</b> (Brier {best?.brier.toFixed(3)}). Always saying 50% scores 0.250.</li>
              <li>{clear ? 'The 95% interval excludes zero, so the gap between agents is unlikely to be chance.' : 'No clear winner: the gap between agents could be chance.'}</li>
              <li>Average calibration gap: {gap.toFixed(1)} points. Smaller means more trustworthy confidence.</li>
              <li>Easiest topic: {s.topics[0]?.topic}. Hardest: {s.topics[s.topics.length - 1]?.topic}.</li>
              <li>Documents stored: {s.documents.toLocaleString()}.</li>
            </ul>
            {source === 'synthetic' && <p className="note">These numbers are generated, so they are not research findings.</p>}
          </section>
        </div>}
      </div>
    </main>
  )
}