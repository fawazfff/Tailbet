import { useRef, useState, type ComponentRef } from 'react'
import { Image, Linking, ScrollView, Text, View, useWindowDimensions, type ImageSourcePropType } from 'react-native'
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

const CARDS: { title: string; body: string; image: ImageSourcePropType; faucet?: boolean }[] = [
  {
    title: 'Every coin gets a question',
    body: 'A brand-new Solana coin launches. Tailbet asks: will it still hold at least half of its starting liquidity when the 15 minutes run out?',
    image: require('../../../assets/images/tour/markets.jpg'),
  },
  {
    title: 'Pick a side',
    body: 'Tap Survives if you think it holds on. Tap Rugs if you think it collapses. The multiplier shows what you get paid.',
    image: require('../../../assets/images/tour/settled.jpg'),
  },
  {
    title: 'CoinGecko settles it',
    body: 'When the timer ends we read the real liquidity from the CoinGecko API. Winners are paid automatically, nobody has to tap anything.',
    image: require('../../../assets/images/tour/market-win.jpg'),
  },
  {
    title: 'Get free play SOL',
    body: 'Tailbet uses devnet play money, never real money. Tap Get free SOL in the Wallet tab and the house sends you some. If it is ever busy, the Solana faucet is one tap away.',
    image: require('../../../assets/images/tour/wallet.jpg'),
    faucet: true,
  },
]

export function Tour() {
  const c = useColors()
  const insets = useSafeAreaInsets()
  const { width, height } = useWindowDimensions()
  const imgH = Math.min(height * 0.42, 380)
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
          <View key={card.title} style={{ width, paddingHorizontal: 28, justifyContent: 'center', gap: 14 }}>
            <View style={{ height: imgH, alignItems: 'center' }}>
              <Image
                source={card.image}
                resizeMode="cover"
                style={{ height: imgH, aspectRatio: 562 / 1280, borderRadius: 22, borderCurve: 'continuous', borderWidth: 1, borderColor: c.fill }}
              />
            </View>
            <Text style={{ color: c.label, fontSize: 26, fontWeight: '800', letterSpacing: -0.5 }}>{card.title}</Text>
            <Text style={{ color: c.secondary, fontSize: 16, lineHeight: 23 }}>{card.body}</Text>
            {card.faucet ? (
              <PressScale
                onPress={() => void Linking.openURL('https://faucet.solana.com')}
                label="Open the Solana faucet"
                style={{ minHeight: 44, alignItems: 'flex-start', justifyContent: 'center' }}
              >
                <Text style={{ color: c.accent, fontSize: 16, fontWeight: '600' }}>Open the Solana faucet</Text>
              </PressScale>
            ) : null}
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
