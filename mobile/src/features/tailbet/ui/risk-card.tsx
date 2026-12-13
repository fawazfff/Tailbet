import { Text, View } from 'react-native'

import { useCoin } from '@/features/tailbet/data-access/queries'
import { redFlags } from '@/features/tailbet/tailbet-feature-check'
import { useColors } from '@/features/tailbet/ui/theme'

/** CoinGecko token data turned into plain words: what could go wrong with this coin. */
export function RiskCard({ token }: { token: string }) {
  const c = useColors()
  const { data, isLoading } = useCoin(token)
  const card = { backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous' as const, padding: 16, gap: 10 }
  if (isLoading) return <View style={card}><Text style={{ color: c.secondary }}>Checking this coin</Text></View>
  if (!data) {
    return (
      <View style={card}>
        <Text style={{ color: c.label, fontWeight: '700' }}>Risk check</Text>
        <Text style={{ color: c.secondary }}>CoinGecko has no token data yet. New coins are risky by nature.</Text>
      </View>
    )
  }
  const flags = redFlags(data.vitals)
  const bad = flags.filter((f) => f.level === 'bad').length
  const label = bad >= 2 ? 'High risk' : bad === 1 || flags.length >= 2 ? 'Medium risk' : 'Lower risk'
  const color = bad >= 2 ? c.red : bad === 1 || flags.length >= 2 ? c.secondary : c.green
  return (
    <View style={card}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <Text style={{ color: c.label, fontWeight: '700' }}>Risk check</Text>
        <Text style={{ color, fontWeight: '700' }}>{label}</Text>
      </View>
      {flags.length === 0 ? (
        <Text style={{ color: c.secondary }}>No red flags in the CoinGecko token data.</Text>
      ) : (
        flags.map((f) => (
          <Text key={f.text} style={{ color: f.level === 'bad' ? c.red : c.secondary, fontSize: 14 }}>
            {f.level === 'bad' ? 'Warning: ' : ''}
            {f.text}
          </Text>
        ))
      )}
      <Text style={{ color: c.secondary, fontSize: 12 }}>Data by Coingecko API. A signal, not advice.</Text>
    </View>
  )
}
