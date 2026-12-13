import { useEffect, useState, type ReactNode } from 'react'
import { useColors } from '@/features/tailbet/ui/theme'
import { Image, Linking, Pressable, Text, View } from 'react-native'

export const GREEN = '#30B856'
export const RED = '#F0524A'
export const AMBER = '#E8A100'

/** Ticks once a second so countdowns stay live. */
export function useNow(intervalMs = 1000) {
  const [now, setNow] = useState(() => Math.floor(Date.now() / 1000))
  useEffect(() => {
    const t = setInterval(() => setNow(Math.floor(Date.now() / 1000)), intervalMs)
    return () => clearInterval(t)
  }, [intervalMs])
  return now
}

/** Required attribution: shown wherever CoinGecko data appears. */
export function CoingeckoCredit({ className = '' }: { className?: string }) {
  return (
    <Pressable
      accessibilityRole="link"
      className={className}
      onPress={() => void Linking.openURL('https://www.coingecko.com/en/api')}
    >
      <Text className="text-center text-xs text-neutral-500 dark:text-neutral-400">Data by Coingecko API</Text>
    </Pressable>
  )
}

export function OddsBar({ pYes, height = 10 }: { pYes: number; height?: number }) {
  const yes = Math.max(0.02, Math.min(0.98, pYes))
  return (
    <View className="flex-row overflow-hidden rounded-full" style={{ height }}>
      <View style={{ flex: yes, backgroundColor: GREEN }} />
      <View style={{ flex: 1 - yes, backgroundColor: RED }} />
    </View>
  )
}

/** Liquidity kept, with the 50% survival line marked. The one number the whole app is about. */
export function RetentionGauge({ retention, resolved }: { retention: number | null; resolved?: boolean }) {
  if (retention === null) return null
  const shown = Math.max(0, Math.min(1.5, retention))
  const ok = retention >= 0.5
  const color = ok ? GREEN : RED
  return (
    <View className="gap-2">
      <View className="flex-row items-end justify-between">
        <Text className="text-xs font-semibold uppercase tracking-wider text-neutral-500 dark:text-neutral-400">
          {resolved ? 'Final liquidity kept' : 'Liquidity kept now'}
        </Text>
        <Text className="text-3xl font-extrabold" style={{ color, fontVariant: ['tabular-nums'] }}>
          {Math.round(retention * 100)}%
        </Text>
      </View>
      <View className="h-3 overflow-hidden rounded-full bg-neutral-200 dark:bg-neutral-800">
        <View style={{ width: `${(shown / 1.5) * 100}%`, height: 12, backgroundColor: color, borderRadius: 6 }} />
        <View
          style={{ position: 'absolute', left: `${(0.5 / 1.5) * 100}%`, top: 0, bottom: 0, width: 2, backgroundColor: '#F59E0B' }}
        />
      </View>
      <Text className="text-xs text-neutral-500 dark:text-neutral-400">
        Below the amber 50% line the coin counts as rugged.
      </Text>
    </View>
  )
}

export function Stat({ label, value, tone }: { label: string; value: string; tone?: 'good' | 'bad' | 'warn' }) {
  const color = tone === 'good' ? GREEN : tone === 'bad' ? RED : tone === 'warn' ? AMBER : undefined
  return (
    <View className="min-w-[30%] flex-1 gap-0.5">
      <Text className="text-xs text-neutral-500 dark:text-neutral-400">{label}</Text>
      <Text className="text-base font-semibold text-neutral-900 dark:text-white" style={color ? { color } : undefined}>
        {value}
      </Text>
    </View>
  )
}

export function Panel({ children, className = '' }: { children: ReactNode; className?: string }) {
  const c = useColors()
  return (
    <View
      className={`gap-3 p-4 ${className}`}
      style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous' }}
    >
      {children}
    </View>
  )
}

export function Badge({ text, color }: { text: string; color: string }) {
  const c = useColors()
  const ink = color === GREEN ? c.green : color === RED ? c.red : color === AMBER ? c.secondary : color
  return (
    <View className="rounded-full px-2.5 py-1" style={{ backgroundColor: `${color}26` }}>
      <Text className="text-xs font-semibold" style={{ color: ink, fontVariant: ['tabular-nums'] }}>
        {text}
      </Text>
    </View>
  )
}

export function explorerTx(sig: string) {
  return `https://explorer.solana.com/tx/${sig}?cluster=devnet`
}

const HUES = ['#2563EB', '#7C3AED', '#0891B2', '#DB2777', '#EA580C', '#16A34A', '#4F46E5']

/** Token picture, or a coloured letter when CoinGecko has none or it fails to load. */
export function CoinAvatar({ uri, symbol, size = 44 }: { uri?: string | null; symbol: string; size?: number }) {
  const [failed, setFailed] = useState(false)
  const hue = HUES[[...symbol].reduce((a, c) => a + c.charCodeAt(0), 0) % HUES.length]
  if (uri && !failed) {
    return (
      <Image
        source={{ uri }}
        onError={() => setFailed(true)}
        style={{ width: size, height: size, borderRadius: size / 2, backgroundColor: '#27272A' }}
      />
    )
  }
  return (
    <View style={{ width: size, height: size, borderRadius: size / 2, backgroundColor: hue, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: '#fff', fontWeight: '800', fontSize: size * 0.42 }}>{symbol.slice(0, 1).toUpperCase()}</Text>
    </View>
  )
}
