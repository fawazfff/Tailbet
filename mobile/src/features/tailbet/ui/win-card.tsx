import * as Sharing from 'expo-sharing'
import { useRef, type ComponentRef } from 'react'
import { Share, Text, View } from 'react-native'
import ViewShot from 'react-native-view-shot'

import { PressScale } from '@/features/tailbet/ui/motion'
import { Identicon } from '@/features/tailbet/ui/parts'
import { useColors } from '@/features/tailbet/ui/theme'

/** A shareable picture of a win. Falls back to plain text if the phone cannot share images. */
export function ShareWin({ symbol, profit, autopsy }: { symbol: string; profit: number; autopsy: string | null }) {
  const c = useColors()
  const ref = useRef<ComponentRef<typeof ViewShot>>(null)
  const amount = `+${(profit / 1e9).toFixed(3)} SOL`

  async function share() {
    try {
      const uri = await ref.current?.capture?.()
      if (uri && (await Sharing.isAvailableAsync())) {
        await Sharing.shareAsync(uri, { mimeType: 'image/png', dialogTitle: 'Share your win' })
        return
      }
    } catch {
      /* fall through to text */
    }
    await Share.share({ message: `Called $${symbol} on Tailbet: ${amount}. ${autopsy ?? ''} Data by Coingecko API.` })
  }

  return (
    <View style={{ gap: 12 }}>
      <ViewShot ref={ref} options={{ format: 'png', quality: 1 }}>
        <View style={{ backgroundColor: '#0B1220', borderRadius: 24, padding: 24, gap: 14 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
            <Identicon seed={symbol} size={44} />
            <Text style={{ color: '#FFFFFF', fontSize: 22, fontWeight: '800' }}>${symbol}</Text>
          </View>
          <Text style={{ color: '#32D74B', fontSize: 44, fontWeight: '800', letterSpacing: -1 }}>{amount}</Text>
          {autopsy ? <Text style={{ color: '#C7CCD6', fontSize: 15 }}>{autopsy}</Text> : null}
          <Text style={{ color: '#9AA3B2', fontSize: 12 }}>Tailbet on Solana devnet. Data by Coingecko API.</Text>
        </View>
      </ViewShot>
      <PressScale
        onPress={() => void share()}
        style={{ minHeight: 48, borderRadius: 14, borderCurve: 'continuous', backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}
      >
        <Text style={{ color: c.onAccent, fontWeight: '700', fontSize: 16 }}>Share your win</Text>
      </PressScale>
    </View>
  )
}
