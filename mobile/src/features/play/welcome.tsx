import { useToast } from 'heroui-native/toast'
import { useState } from 'react'
import { ActivityIndicator, Image, Text, View } from 'react-native'
import Animated, { FadeInDown } from 'react-native-reanimated'
import { useSafeAreaInsets } from 'react-native-safe-area-context'

import { usePlayer } from '@/features/play/use-player'
import { markWelcomed } from '@/features/play/welcome-store'
import { PressScale } from '@/features/tailbet/ui/motion'
import { useColors } from '@/features/tailbet/ui/theme'

/** One short screen on first launch. Two ways in, and a way to just look around. */
export function Welcome() {
  const c = useColors()
  const insets = useSafeAreaInsets()
  const { startPlaying, connect } = usePlayer()
  const { toast } = useToast()
  const [busy, setBusy] = useState(false)

  async function play() {
    setBusy(true)
    try {
      await startPlaying()
      markWelcomed()
    } catch (e) {
      toast.show({ label: 'Could not start', description: e instanceof Error ? e.message : String(e), variant: 'danger' })
    } finally {
      setBusy(false)
    }
  }

  async function wallet() {
    try {
      await connect()
      markWelcomed()
    } catch {
      /* user cancelled */
    }
  }

  return (
    <View style={{ flex: 1, backgroundColor: c.bg, paddingTop: insets.top + 48, paddingBottom: insets.bottom + 20, paddingHorizontal: 24 }}>
      <Animated.View entering={FadeInDown.duration(500)} style={{ flex: 1, justifyContent: 'center', gap: 16 }}>
        <Image source={require('../../../assets/images/icon.png')} style={{ width: 84, height: 84, borderRadius: 20, borderCurve: 'continuous' }} />
        <Text style={{ color: c.label, fontSize: 36, fontWeight: '800', letterSpacing: -0.8 }}>Tailbet</Text>
        <Text style={{ color: c.secondary, fontSize: 18, lineHeight: 26 }}>
          Brand-new Solana coins launch every minute and many collapse. Back the ones you think hold on, or bet on the
          rug.
        </Text>
        <Text style={{ color: c.secondary, fontSize: 15 }}>Free devnet money. Nothing real is at stake.</Text>
      </Animated.View>

      <Animated.View entering={FadeInDown.delay(150).duration(500)} style={{ gap: 12 }}>
        <PressScale
          onPress={() => void wallet()}
          label="Connect a wallet"
          style={{ backgroundColor: c.accent, borderRadius: 16, borderCurve: 'continuous', minHeight: 56, alignItems: 'center', justifyContent: 'center' }}
        >
          <Text style={{ color: c.onAccent, fontSize: 17, fontWeight: '700' }}>Connect wallet (Phantom, Solflare, Seeker)</Text>
        </PressScale>
        <PressScale
          onPress={() => void play()}
          disabled={busy}
          label="Play without a wallet"
          style={{ backgroundColor: c.fill, borderRadius: 16, borderCurve: 'continuous', minHeight: 56, alignItems: 'center', justifyContent: 'center' }}
        >
          {busy ? <ActivityIndicator color={c.label} /> : <Text style={{ color: c.label, fontSize: 17, fontWeight: '600' }}>Play without a wallet</Text>}
        </PressScale>
        <PressScale
          onPress={() => {
            void startPlaying().catch(() => undefined)
            markWelcomed()
          }}
          label="Look around first" style={{ minHeight: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ color: c.accent, fontSize: 16 }}>Look around first</Text>
        </PressScale>
      </Animated.View>
    </View>
  )
}
