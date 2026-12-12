import { useEffect, useState, type ReactNode } from 'react'
import { Linking, Pressable, Text, View } from 'react-native'

export const GREEN = '#22C55E'
export const RED = '#EF4444'
export const AMBER = '#F59E0B'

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
  return (
    <View
      className={`gap-3 rounded-2xl border border-neutral-200 bg-neutral-50 p-4 dark:border-neutral-800 dark:bg-neutral-900 ${className}`}
    >
      {children}
    </View>
  )
}

export function Badge({ text, color }: { text: string; color: string }) {
  return (
    <View className="rounded-full px-2.5 py-1" style={{ backgroundColor: `${color}22` }}>
      <Text className="text-xs font-semibold" style={{ color }}>
        {text}
      </Text>
    </View>
  )
}

export function explorerTx(sig: string) {
  return `https://explorer.solana.com/tx/${sig}?cluster=devnet`
}
