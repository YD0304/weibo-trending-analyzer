import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import type { TrendingEntry } from '../types'
import SparkLine from '../components/SparkLine'
import AnomalyBadge from '../components/AnomalyBadge'

export default function Dashboard() {
  const [entries, setEntries] = useState<TrendingEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [lastRefresh, setLastRefresh] = useState(new Date())

  const load = () => {
    setLoading(true)
    api.getLatest()
      .then(data => { setEntries(data); setLastRefresh(new Date()) })
      .catch(e => setError(String(e)))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
    const id = setInterval(load, 60_000)
    return () => clearInterval(id)
  }, [])

  if (loading && entries.length === 0)
    return <div className="text-gray-400 animate-pulse">Loading trending topics…</div>
  if (error)
    return <div className="text-red-400">Error: {error}</div>

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-xl font-semibold">微博热搜榜 · Live Trending</h1>
        <span className="text-xs text-gray-500">
          Updated {lastRefresh.toLocaleTimeString()}
          <button onClick={load} className="ml-3 text-gray-400 hover:text-white">↻</button>
        </span>
      </div>

      {entries.length === 0 ? (
        <p className="text-gray-500">No data yet — the scraper hasn't run. Try again in a minute.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-gray-400 text-left">
                <th className="pb-2 w-10">#</th>
                <th className="pb-2">Topic</th>
                <th className="pb-2 w-24 text-right">Heat</th>
                <th className="pb-2 w-20">Trend</th>
                <th className="pb-2 w-28">Category</th>
                <th className="pb-2 w-28">Status</th>
              </tr>
            </thead>
            <tbody>
              {entries.map(e => (
                <tr
                  key={e.id}
                  className={`border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors ${
                    e.is_anomaly ? 'bg-yellow-900/10' : ''
                  }`}
                >
                  <td className="py-2 text-gray-500 font-mono">{e.rank}</td>
                  <td className="py-2">
                    <Link
                      to={`/topics/${encodeURIComponent(e.topic_name)}`}
                      className="text-blue-400 hover:text-blue-300 hover:underline"
                    >
                      {e.topic_name}
                    </Link>
                  </td>
                  <td className="py-2 text-right font-mono text-gray-300">
                    {e.heat_score ? (e.heat_score / 10_000).toFixed(0) + 'w' : '—'}
                  </td>
                  <td className="py-2">
                    <SparkLine data={[{ value: e.heat_score ?? 0 }]} />
                  </td>
                  <td className="py-2 text-gray-400">{e.category ?? '—'}</td>
                  <td className="py-2">
                    <AnomalyBadge anomalyType={e.anomaly_type} isBreaking={e.is_breaking} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
