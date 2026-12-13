import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import type { TrendingEntry } from '../types'
import AnomalyBadge from '../components/AnomalyBadge'

export default function Explore() {
  const [entries, setEntries] = useState<TrendingEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')

  useEffect(() => {
    api.getLatest()
      .then(setEntries)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const categories = Array.from(new Set(entries.map(e => e.category).filter(Boolean))) as string[]

  const filtered = entries.filter(e => {
    const matchSearch = !search || e.topic_name.includes(search)
    const matchCat = !category || e.category === category
    return matchSearch && matchCat
  })

  if (loading) return <div className="text-gray-400 animate-pulse">Loading…</div>

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold">Explore Topics</h1>

      <div className="flex gap-3">
        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search topic name…"
          className="bg-gray-800 border border-gray-700 rounded px-3 py-1.5 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-blue-500 w-64"
        />
        <select
          value={category}
          onChange={e => setCategory(e.target.value)}
          className="bg-gray-800 border border-gray-700 rounded px-3 py-1.5 text-sm text-gray-100 focus:outline-none focus:border-blue-500"
        >
          <option value="">All categories</option>
          {categories.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
        {(search || category) && (
          <button
            onClick={() => { setSearch(''); setCategory('') }}
            className="text-sm text-gray-400 hover:text-white"
          >
            Clear
          </button>
        )}
      </div>

      <p className="text-xs text-gray-500">{filtered.length} topics</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {filtered.map(e => (
          <Link
            key={e.id}
            to={`/topics/${encodeURIComponent(e.topic_name)}`}
            className={`bg-gray-900 border rounded-lg p-4 hover:border-blue-500 transition-colors ${
              e.is_anomaly ? 'border-orange-700/50' : 'border-gray-800'
            }`}
          >
            <div className="flex items-start justify-between gap-2">
              <span className="text-sm font-medium text-blue-400 leading-snug">{e.topic_name}</span>
              <span className="text-gray-600 font-mono text-xs shrink-0">#{e.rank}</span>
            </div>
            <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
              {e.category && <span className="bg-gray-800 px-1.5 py-0.5 rounded">{e.category}</span>}
              {e.heat_score && <span>{(e.heat_score / 10_000).toFixed(0)}w</span>}
              <AnomalyBadge anomalyType={e.anomaly_type} isBreaking={e.is_breaking} />
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
