import Ionicons from '@expo/vector-icons/Ionicons'
import { Text, View } from 'react-native'

import { useColors } from '@/features/tailbet/ui/theme'
import type { Radar } from '@/lib/api'

/** Rug radar: how new coins did over the last day, and how often the odds called it. */
export function RugRadar({ radar }: { radar?: Radar }) {
  const c = useColors()
  if (!radar || radar.settled === 0) return null
  const cell = (label: string, value: string, color?: string) => (
    <View style={{ flex: 1, gap: 2 }}>
      <Text style={{ color: color ?? c.label, fontSize: 24, fontWeight: '800', fontVariant: ['tabular-nums'] }}>{value}</Text>
      <Text style={{ color: c.secondary, fontSize: 12 }}>{label}</Text>
    </View>
  )
  return (
    <View
      accessibilityLabel={`Rug radar, last ${radar.hours} hours: ${radar.settled} coins settled, ${radar.ruggedPct}% rugged, the odds called ${radar.oddsRightPct}% right`}
      style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous', padding: 16, gap: 12 }}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Ionicons name="pulse" size={18} color={c.accent} />
        <Text style={{ color: c.label, fontSize: 16, fontWeight: '700', flex: 1 }}>Rug radar</Text>
        <Text style={{ color: c.secondary, fontSize: 13 }}>last {radar.hours}h</Text>
      </View>
      <View style={{ flexDirection: 'row' }}>
        {cell('new coins settled', String(radar.settled))}
        {cell('rugged', `${radar.ruggedPct}%`, c.red)}
        {cell('odds called it', `${radar.oddsRightPct}%`, c.green)}
      </View>
      <Text style={{ color: c.secondary, fontSize: 12 }}>
        Settled by CoinGecko liquidity at each deadline. The odds are the crowd&apos;s bets on top of CoinGecko-based opening odds.
      </Text>
    </View>
  )
}
