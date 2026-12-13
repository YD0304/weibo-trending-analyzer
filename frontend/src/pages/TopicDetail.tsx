import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ReferenceLine, Area, AreaChart,
} from 'recharts'
import { api } from '../api'
import type { TopicHistoryPoint, ForecastPoint } from '../types'
import AnomalyBadge from '../components/AnomalyBadge'

export default function TopicDetail() {
  const { name } = useParams<{ name: string }>()
  const decoded = decodeURIComponent(name ?? '')
  const [history, setHistory] = useState<TopicHistoryPoint[]>([])
  const [forecast, setForecast] = useState<ForecastPoint[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!decoded) return
    setLoading(true)
    Promise.all([
      api.getTopicHistory(decoded),
      api.getForecast(decoded).catch(() => [] as ForecastPoint[]),
    ]).then(([h, f]) => {
      setHistory([...h].reverse())
      setForecast(f)
    }).finally(() => setLoading(false))
  }, [decoded])

  if (loading) return <div className="text-gray-400 animate-pulse">Loading…</div>

  const histData = history.map(h => ({
    time: new Date(h.collected_at).toLocaleTimeString(),
    rank: h.rank,
    heat: h.heat_score,
    anomaly: h.is_anomaly,
  }))

  const fcData = forecast.map(f => ({
    time: new Date(f.ds).toLocaleTimeString(),
    yhat: Math.round(f.yhat),
    lower: Math.round(f.yhat_lower),
    upper: Math.round(f.yhat_upper),
  }))

  return (
    <div className="space-y-8">
      <div className="flex items-center gap-3">
        <Link to="/" className="text-gray-400 hover:text-white text-sm">← Back</Link>
        <h1 className="text-xl font-semibold">{decoded}</h1>
      </div>

      <section>
        <h2 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-3">Topic Lifecycle — Rank over Time</h2>
        {histData.length === 0 ? (
          <p className="text-gray-500 text-sm">No history yet.</p>
        ) : (
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={histData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#9ca3af' }} interval="preserveStartEnd" />
              <YAxis reversed tick={{ fontSize: 11, fill: '#9ca3af' }} />
              <Tooltip contentStyle={{ background: '#1f2937', border: 'none' }} />
              <Line type="monotone" dataKey="rank" stroke="#60a5fa" strokeWidth={2} dot={false} />
              {histData.filter(d => d.anomaly).map((d, i) => (
                <ReferenceLine key={i} x={d.time} stroke="#f97316" strokeDasharray="4 2" />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>

      <section>
        <h2 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-3">Heat Score Forecast (next 4h)</h2>
        {fcData.length === 0 ? (
          <p className="text-gray-500 text-sm">Not enough data for forecast yet.</p>
        ) : (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={fcData}>
              <defs>
                <linearGradient id="fcGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#9ca3af' }} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11, fill: '#9ca3af' }} />
              <Tooltip contentStyle={{ background: '#1f2937', border: 'none' }} />
              <Area type="monotone" dataKey="upper" stroke="none" fill="#ef444430" />
              <Area type="monotone" dataKey="yhat" stroke="#ef4444" strokeWidth={2} fill="url(#fcGrad)" />
              <Area type="monotone" dataKey="lower" stroke="none" fill="#ef444410" />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </section>

      <section>
        <h2 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-3">Anomaly Log</h2>
        {history.filter(h => h.is_anomaly).length === 0 ? (
          <p className="text-gray-500 text-sm">No anomalies detected.</p>
        ) : (
          <ul className="space-y-1 text-sm">
            {history.filter(h => h.is_anomaly).map((h, i) => (
              <li key={i} className="flex items-center gap-3 text-gray-300">
                <span className="text-gray-500 font-mono">{new Date(h.collected_at).toLocaleString()}</span>
                <AnomalyBadge anomalyType={h.anomaly_type} isBreaking={false} />
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
