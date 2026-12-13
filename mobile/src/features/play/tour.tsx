import { useRef, useState, type ComponentRef } from 'react'
import { ScrollView, Text, View, useWindowDimensions } from 'react-native'
import { useSafeAreaInsets } from 'react-native-safe-area-context'
import { createMMKV } from 'react-native-mmkv'
import { useSyncExternalStore } from 'react'

import { PressScale } from '@/features/tailbet/ui/motion'
import { useColors } from '@/features/tailbet/ui/theme'

const storage = createMMKV({ id: 'tailbet-ui' })
const listeners = new Set<() => void>()
export const finishTour = () => {
  storage.set('toured', true)
  listeners.forEach((l) => l())
}
export const useToured = () =>
  useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => storage.getBoolean('toured') ?? false,
  )

const CARDS = [
  { title: 'Every coin gets a question', body: 'A brand-new Solana coin launches. Tailbet asks: will it still hold at least half of its starting liquidity when the clock runs out?' },
  { title: 'Pick a side', body: 'Survives if you think it holds on. Rugs if you think it collapses, which also works as a hedge on a coin you hold. Everything is free devnet money.' },
  { title: 'CoinGecko settles it', body: 'When the timer ends we read the real liquidity from the CoinGecko API. Winners are paid automatically from the escrow wallet. No tapping, no waiting on anyone.' },
]

export function Tour() {
  const c = useColors()
  const insets = useSafeAreaInsets()
  const { width } = useWindowDimensions()
  const ref = useRef<ComponentRef<typeof ScrollView>>(null)
  const [i, setI] = useState(0)
  const last = i === CARDS.length - 1
  return (
    <View style={{ flex: 1, backgroundColor: c.bg, paddingTop: insets.top + 24, paddingBottom: insets.bottom + 20 }}>
      <ScrollView
        ref={ref}
        horizontal
        pagingEnabled
        showsHorizontalScrollIndicator={false}
        onMomentumScrollEnd={(e) => setI(Math.round(e.nativeEvent.contentOffset.x / width))}
        style={{ flex: 1 }}
      >
        {CARDS.map((card) => (
          <View key={card.title} style={{ width, paddingHorizontal: 28, justifyContent: 'center', gap: 16 }}>
            <Text style={{ color: c.label, fontSize: 32, fontWeight: '800', letterSpacing: -0.6 }}>{card.title}</Text>
            <Text style={{ color: c.secondary, fontSize: 18, lineHeight: 27 }}>{card.body}</Text>
          </View>
        ))}
      </ScrollView>
      <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8, marginBottom: 16 }}>
        {CARDS.map((_, k) => (
          <View key={k} style={{ width: k === i ? 22 : 8, height: 8, borderRadius: 4, backgroundColor: k === i ? c.accent : c.fill }} />
        ))}
      </View>
      <View style={{ paddingHorizontal: 24 }}>
        <PressScale
          onPress={() => (last ? finishTour() : ref.current?.scrollTo({ x: (i + 1) * width, animated: true }))}
          style={{ minHeight: 56, borderRadius: 16, borderCurve: 'continuous', backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}
        >
          <Text style={{ color: c.onAccent, fontSize: 17, fontWeight: '700' }}>{last ? 'Start betting' : 'Next'}</Text>
        </PressScale>
      </View>
    </View>
  )
}
