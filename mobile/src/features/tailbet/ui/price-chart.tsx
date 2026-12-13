import { useQuery } from '@tanstack/react-query'
import { Text, View } from 'react-native'
import Svg, { Defs, LinearGradient, Path, Stop } from 'react-native-svg'

import { useColors } from '@/features/tailbet/ui/theme'
import { api } from '@/lib/api'

/** Last hour of CoinGecko one-minute prices. The line is green when the coin is up over the hour, red when down. */
export function PriceChart({ pool, height = 120 }: { pool: string; height?: number }) {
  const c = useColors()
  const { data, isLoading } = useQuery({
    queryKey: ['tb-chart', pool],
    queryFn: () => api.chart(pool),
    refetchInterval: 20_000,
  })
  const pts = data?.points ?? []
  if (isLoading) return <Text style={{ color: c.secondary }}>Loading chart</Text>
  if (pts.length < 3) return <Text style={{ color: c.secondary }}>No price history yet for this pool.</Text>

  const W = 320
  const vals = pts.map((p) => p.c)
  const lo = Math.min(...vals)
  const hi = Math.max(...vals)
  const span = hi - lo || hi * 0.01 || 1
  const x = (i: number) => (i / (pts.length - 1)) * W
  const y = (v: number) => height - 6 - ((v - lo) / span) * (height - 12)
  const line = pts.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p.c).toFixed(1)}`).join(' ')
  const up = vals[vals.length - 1] >= vals[0]
  const color = up ? c.green : c.red
  const change = ((vals[vals.length - 1] - vals[0]) / (vals[0] || 1)) * 100

  return (
    <View style={{ gap: 6 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
        <Text style={{ color: c.secondary, fontSize: 13 }}>Price, last hour</Text>
        <Text style={{ color, fontWeight: '700', fontVariant: ['tabular-nums'] }}>
          {change >= 0 ? '+' : ''}
          {change.toFixed(1)}%
        </Text>
      </View>
      <Svg width="100%" height={height} viewBox={`0 0 ${W} ${height}`} preserveAspectRatio="none">
        <Defs>
          <LinearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
            <Stop offset="0" stopColor={color} stopOpacity="0.28" />
            <Stop offset="1" stopColor={color} stopOpacity="0" />
          </LinearGradient>
        </Defs>
        <Path d={`${line} L${W},${height} L0,${height} Z`} fill="url(#fill)" />
        <Path d={line} fill="none" stroke={color} strokeWidth={2} strokeLinejoin="round" />
      </Svg>
    </View>
  )
}
