interface Props {
  anomalyType: string | null
  isBreaking: boolean
}

export default function AnomalyBadge({ anomalyType, isBreaking }: Props) {
  if (anomalyType === 'heat_spike')
    return <span className="text-xs bg-orange-500/20 text-orange-400 px-1.5 py-0.5 rounded">🔥 spike</span>
  if (anomalyType === 'rank_jump')
    return <span className="text-xs bg-purple-500/20 text-purple-400 px-1.5 py-0.5 rounded">⚡ jump</span>
  if (isBreaking)
    return <span className="text-xs bg-red-500/20 text-red-400 px-1.5 py-0.5 rounded">NEW</span>
  return null
}
