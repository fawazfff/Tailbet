import { ActivityIndicator, Modal, Pressable, Text, View } from 'react-native'

import { PressScale } from '@/features/tailbet/ui/motion'
import { useColors } from '@/features/tailbet/ui/theme'

/** Last look before money moves: what you stake, what you could win, and the rule. */
export function ConfirmSheet({
  visible,
  side,
  symbol,
  stake,
  payout,
  busy,
  onConfirm,
  onCancel,
  note,
}: {
  visible: boolean
  side: 'Y' | 'N' | null
  symbol: string
  stake: string
  payout: string
  busy: boolean
  onConfirm: () => void
  onCancel: () => void
  /** e.g. where you stand against your own daily limit */
  note?: string
}) {
  const c = useColors()
  const color = side === 'Y' ? c.green : c.red
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onCancel}>
      <Pressable style={{ flex: 1, backgroundColor: 'rgba(0,0,0,0.5)' }} onPress={busy ? undefined : onCancel} />
      <View style={{ backgroundColor: c.card, padding: 24, paddingBottom: 36, gap: 14, borderTopLeftRadius: 28, borderTopRightRadius: 28 }}>
        <Text style={{ color: c.label, fontSize: 22, fontWeight: '800' }}>
          {side === 'Y' ? 'Survives' : 'Rugs'} on ${symbol}
        </Text>
        <View style={{ gap: 6 }}>
          <Text style={{ color: c.secondary, fontSize: 15 }}>You stake</Text>
          <Text style={{ color: c.label, fontSize: 28, fontWeight: '700', fontVariant: ['tabular-nums'] }}>{stake}</Text>
          <Text style={{ color: color, fontSize: 15, fontWeight: '600' }}>{payout}</Text>
        </View>
        <Text style={{ color: c.secondary, fontSize: 13 }}>
          {side === 'Y'
            ? 'You win if the coin keeps at least half its starting liquidity at the deadline.'
            : 'You win if the coin loses more than half its starting liquidity by the deadline.'}{' '}
          Devnet play money.
        </Text>
        {note ? <Text style={{ color: c.secondary, fontSize: 13, fontWeight: '600' }}>{note}</Text> : null}
        <PressScale
          onPress={onConfirm}
          disabled={busy}
          style={{ minHeight: 56, borderRadius: 16, borderCurve: 'continuous', backgroundColor: color, alignItems: 'center', justifyContent: 'center' }}
        >
          {busy ? <ActivityIndicator color="#000" /> : <Text style={{ color: '#000', fontSize: 17, fontWeight: '800' }}>Confirm bet</Text>}
        </PressScale>
        <PressScale onPress={onCancel} disabled={busy} style={{ minHeight: 44, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ color: c.accent, fontSize: 16 }}>Cancel</Text>
        </PressScale>
      </View>
    </Modal>
  )
}
