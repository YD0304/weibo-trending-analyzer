import { LineChart, Line, ResponsiveContainer, Tooltip } from 'recharts'

interface Props {
  data: { value: number }[]
  color?: string
}

export default function SparkLine({ data, color = '#ef4444' }: Props) {
  return (
    <ResponsiveContainer width={80} height={32}>
      <LineChart data={data}>
        <Line
          type="monotone"
          dataKey="value"
          stroke={color}
          strokeWidth={1.5}
          dot={false}
          isAnimationActive={false}
        />
        <Tooltip
          contentStyle={{ background: '#1f2937', border: 'none', fontSize: 11, padding: '2px 6px' }}
          itemStyle={{ color: '#d1d5db' }}
          formatter={(v: number) => [v.toLocaleString(), 'heat']}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
