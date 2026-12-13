export interface TrendingEntry {
  id: number
  snapshot_id: number
  rank: number
  topic_name: string
  heat_score: number | null
  category: string | null
  is_breaking: boolean
  is_anomaly: boolean
  anomaly_type: string | null
  z_score: number | null
  rank_delta: number | null
  created_at: string
}

export interface TopicHistoryPoint {
  collected_at: string
  rank: number
  heat_score: number | null
  is_anomaly: boolean
  anomaly_type: string | null
}

export interface ForecastPoint {
  ds: string
  yhat: number
  yhat_lower: number
  yhat_upper: number
}
