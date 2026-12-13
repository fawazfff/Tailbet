import Ionicons from '@expo/vector-icons/Ionicons'
import * as Clipboard from 'expo-clipboard'
import { useRouter } from 'expo-router'
import { useToast } from 'heroui-native/toast'
import { useState } from 'react'
import { ActivityIndicator, Alert, ScrollView, Text, View } from 'react-native'
import { useSafeAreaInsets } from 'react-native-safe-area-context'

import { usePlayer } from '@/features/play/use-player'
import { PressScale } from '@/features/tailbet/ui/motion'
import { CoingeckoCredit } from '@/features/tailbet/ui/parts'
import { useColors } from '@/features/tailbet/ui/theme'
import { sol } from '@/features/tailbet/util/format'
import { useGetBalance } from '@/features/wallet/data-access/use-get-balance'
import { WalletUiConnectButton } from '@/features/wallet/ui/wallet-ui-connect-button'
import { api } from '@/lib/api'

function Row({ icon, title, onPress }: { icon: React.ComponentProps<typeof Ionicons>['name']; title: string; onPress: () => void }) {
  const c = useColors()
  return (
    <PressScale onPress={onPress} to={0.99} style={{ flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 52, paddingHorizontal: 16 }}>
      <Ionicons name={icon} size={22} color={c.accent} />
      <Text style={{ color: c.label, fontSize: 17, flex: 1 }}>{title}</Text>
      <Ionicons name="chevron-forward" size={18} color={c.secondary} />
    </PressScale>
  )
}

export function WalletHome() {
  const c = useColors()
  const router = useRouter()
  const insets = useSafeAreaInsets()
  const { toast } = useToast()
  const { address, kind, connect, startPlaying, forgetPlayWallet } = usePlayer()
  const { data, refetch } = useGetBalance(address as never)
  const [busy, setBusy] = useState(false)
  const balance = data ? Number(data.value) : null
  const card = { backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous' as const }

  async function topUp() {
    if (!address) return
    setBusy(true)
    try {
      const r = await api.faucet(address)
      toast.show({
        label: r.sent > 0 ? 'Play SOL added' : 'You are topped up',
        description: r.sent > 0 ? `${sol(r.sent)} on the way.` : (r.reason ?? 'Nothing needed.'),
        variant: r.sent > 0 ? 'success' : 'default',
      })
      setTimeout(() => void refetch(), 2500)
    } catch (e) {
      toast.show({ label: 'Could not top up', description: e instanceof Error ? e.message : String(e), variant: 'danger' })
    } finally {
      setBusy(false)
    }
  }

  async function copy() {
    if (!address) return
    await Clipboard.setStringAsync(address)
    toast.show({ label: 'Address copied', variant: 'success' })
  }

  function reset() {
    Alert.alert('Reset play wallet?', 'You will lose this play wallet and its devnet SOL. A new one is made when you tap Play instantly.', [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Reset', style: 'destructive', onPress: forgetPlayWallet },
    ])
  }

  return (
    <ScrollView
      style={{ flex: 1, backgroundColor: c.bg }}
      contentContainerStyle={{ gap: 14, paddingHorizontal: 16, paddingTop: insets.top + 12, paddingBottom: 120 }}
    >
      <Text style={{ color: c.label, fontSize: 34, fontWeight: '800', letterSpacing: -0.8 }}>Wallet</Text>

      {address ? (
        <View style={{ ...card, padding: 20, gap: 6 }}>
          <Text style={{ color: c.secondary, fontSize: 14 }}>
            {kind === 'play' ? 'Play wallet on this phone' : 'Connected wallet'} on devnet
          </Text>
          <Text style={{ color: c.label, fontSize: 44, fontWeight: '700', letterSpacing: -1, fontVariant: ['tabular-nums'] }}>
            {balance === null ? '...' : sol(balance, 3)}
          </Text>
          <PressScale onPress={() => void copy()} style={{ minHeight: 44, justifyContent: 'center' }}>
            <Text style={{ color: c.secondary, fontSize: 14 }}>
              {address.slice(0, 6)}...{address.slice(-6)}  (tap to copy)
            </Text>
          </PressScale>
          <PressScale
            onPress={() => void topUp()}
            disabled={busy}
            style={{ minHeight: 48, borderRadius: 14, borderCurve: 'continuous', backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}
          >
            {busy ? <ActivityIndicator color={c.onAccent} /> : <Text style={{ color: c.onAccent, fontWeight: '700', fontSize: 16 }}>Get free play SOL</Text>}
          </PressScale>
        </View>
      ) : (
        <View style={{ ...card, padding: 20, gap: 12 }}>
          <Text style={{ color: c.label, fontSize: 20, fontWeight: '700' }}>No wallet yet</Text>
          <PressScale
            onPress={() => void startPlaying()}
            style={{ minHeight: 48, borderRadius: 14, borderCurve: 'continuous', backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}
          >
            <Text style={{ color: c.onAccent, fontWeight: '700', fontSize: 16 }}>Play instantly</Text>
          </PressScale>
        </View>
      )}

      {kind !== 'wallet' ? (
        <View style={{ ...card, padding: 16, gap: 8 }}>
          <Text style={{ color: c.secondary, fontSize: 14 }}>Prefer your own wallet? Set it to devnet first.</Text>
          <WalletUiConnectButton connect={connect} size="lg">
            Connect Phantom, Solflare or Seeker
          </WalletUiConnectButton>
        </View>
      ) : null}

      <View style={{ ...card, overflow: 'hidden' }}>
        <Row icon="time-outline" title="Activity" onPress={() => router.push('/activity' as never)} />
        <Row icon="settings-outline" title="Settings" onPress={() => router.push('/settings' as never)} />
        {kind === 'play' ? <Row icon="trash-outline" title="Reset play wallet" onPress={reset} /> : null}
      </View>

      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}
