import type { TrendingEntry, TopicHistoryPoint, ForecastPoint } from './types'

const BASE = '/api'

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json() as Promise<T>
}

export const api = {
  getLatest: () => get<TrendingEntry[]>('/trending/latest'),
  getTopicHistory: (name: string) =>
    get<TopicHistoryPoint[]>(`/trending/topics/${encodeURIComponent(name)}`),
  getForecast: (name: string, periods = 16) =>
    get<ForecastPoint[]>(`/analytics/forecast/${encodeURIComponent(name)}?periods=${periods}`),
}
