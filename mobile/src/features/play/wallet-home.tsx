import Ionicons from '@expo/vector-icons/Ionicons'
import * as Clipboard from 'expo-clipboard'
import { useRouter } from 'expo-router'
import { useToast } from 'heroui-native/toast'
import { useState } from 'react'
import { ActivityIndicator, Alert, Linking, ScrollView, Text, TextInput, View } from 'react-native'
import { useSafeAreaInsets } from 'react-native-safe-area-context'

import { usePlayer } from '@/features/play/use-player'
import { SeekerLine } from '@/features/play/seeker-line'
import { setUsername, useUsername } from '@/features/play/profile-store'
import { CHECKS_FOR_STREAK, useResearch } from '@/features/play/habits-store'
import { useLeaderboard, usePositions } from '@/features/tailbet/data-access/queries'
import { PressScale } from '@/features/tailbet/ui/motion'
import { CoingeckoCredit, Identicon, explorerTx } from '@/features/tailbet/ui/parts'
import { useColors } from '@/features/tailbet/ui/theme'
import { sol } from '@/features/tailbet/util/format'
import { useGetBalance } from '@/features/wallet/data-access/use-get-balance'
import { WalletUiConnectButton } from '@/features/wallet/ui/wallet-ui-connect-button'
import { api } from '@/lib/api'

const short = (a: string) => `${a.slice(0, 4)}...${a.slice(-4)}`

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

function Section({ title }: { title: string }) {
  const c = useColors()
  return <Text style={{ color: c.secondary, fontSize: 13, fontWeight: '600', marginTop: 6, marginLeft: 4 }}>{title.toUpperCase()}</Text>
}

export function WalletHome() {
  const c = useColors()
  const router = useRouter()
  const insets = useSafeAreaInsets()
  const { toast } = useToast()
  const { address, kind, connect, startPlaying, forgetPlayWallet } = usePlayer()
  const { data, refetch } = useGetBalance(address as never)
  const { data: pos } = usePositions(address)
  const [period, setPeriod] = useState<'week' | 'all'>('all')
  const { data: lead } = useLeaderboard(period)
  const research = useResearch()
  const name = useUsername()
  const [busy, setBusy] = useState(false)
  const balance = data ? Number(data.value) : null
  const card = { backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous' as const }

  const positions = pos?.positions ?? []
  const settled = positions.filter((p) => p.result !== 'pending')
  const waiting = positions.filter((p) => p.result === 'pending')
  const wins = settled.filter((p) => p.result === 'won').length
  const losses = settled.filter((p) => p.result === 'lost').length
  const net = settled.reduce((s, p) => s + (p.result === 'refunded' ? 0 : p.due - p.staked), 0)
  const rate = wins + losses > 0 ? Math.round((wins / (wins + losses)) * 100) : null
  const stakedWaiting = waiting.reduce((s, p) => s + p.staked, 0)

  async function topUp() {
    if (!address) return
    setBusy(true)
    try {
      const r = await api.faucet(address)
      if (r.sent === 0 && !r.reason?.includes('already have enough')) {
        // house is empty or you hit its daily limit: hand over to the public Solana faucet
        await openFaucet()
        return
      }
      toast.show({
        label: r.sent > 0 ? 'Play SOL added' : 'You are topped up',
        description: r.sent > 0 ? `${sol(r.sent)} on the way.` : (r.reason ?? 'Nothing needed.'),
        variant: r.sent > 0 ? 'success' : 'default',
      })
      setTimeout(() => void refetch(), 2500)
    } catch {
      await openFaucet()
    } finally {
      setBusy(false)
    }
  }

  async function openFaucet() {
    if (!address) return
    await Clipboard.setStringAsync(address)
    toast.show({ label: 'Opening the Solana faucet', description: 'Your address is copied. Paste it there and pick Devnet.', variant: 'success' })
    void Linking.openURL('https://faucet.solana.com')
  }

  async function copy() {
    if (!address) return
    await Clipboard.setStringAsync(address)
    toast.show({ label: 'Address copied', variant: 'success' })
  }

  function reset() {
    Alert.alert('Reset play wallet?', 'You will lose this play wallet and its devnet SOL. A new one is made when you tap Play without a wallet.', [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Reset', style: 'destructive', onPress: forgetPlayWallet },
    ])
  }

  const stat = (label: string, value: string, color?: string) => (
    <View style={{ flex: 1, gap: 2 }}>
      <Text style={{ color: c.secondary, fontSize: 12 }}>{label}</Text>
      <Text style={{ color: color ?? c.label, fontSize: 20, fontWeight: '700', fontVariant: ['tabular-nums'] }}>{value}</Text>
    </View>
  )

  return (
    <ScrollView
      style={{ flex: 1, backgroundColor: c.bg }}
      contentContainerStyle={{ gap: 12, paddingHorizontal: 16, paddingTop: insets.top + 12, paddingBottom: 120 }}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
        <Identicon seed={address ?? 'tailbet'} size={64} />
        <View style={{ flex: 1 }}>
          <TextInput
            defaultValue={name}
            onEndEditing={(e) => setUsername(e.nativeEvent.text)}
            placeholder="Pick a username"
            placeholderTextColor={c.secondary}
            maxLength={20}
            style={{ color: c.label, fontSize: 26, fontWeight: '800', letterSpacing: -0.5, minHeight: 44, padding: 0 }}
          />
          {address ? <SeekerLine address={address} /> : null}
          {address ? (
            <PressScale onPress={() => void copy()} style={{ minHeight: 32, justifyContent: 'center' }}>
              <Text style={{ color: c.secondary, fontSize: 14 }}>
                {kind === 'play' ? 'Play wallet' : 'Connected'} {short(address)}, tap to copy
              </Text>
            </PressScale>
          ) : null}
        </View>
      </View>

      {address ? (
        <>
          <View style={{ ...card, padding: 18, gap: 4 }}>
            <Text style={{ color: c.secondary, fontSize: 14 }}>Balance on devnet</Text>
            <Text style={{ color: c.label, fontSize: 42, fontWeight: '700', letterSpacing: -1, fontVariant: ['tabular-nums'] }}>
              {balance === null ? '...' : sol(balance, 3)}
            </Text>
            <View style={{ flexDirection: 'row', gap: 10, marginTop: 8 }}>
              <PressScale
                onPress={() => void topUp()}
                disabled={busy}
                label="Get free play SOL"
                style={{ flex: 1, minHeight: 48, borderRadius: 14, borderCurve: 'continuous', backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}
              >
                {busy ? <ActivityIndicator color={c.onAccent} /> : <Text style={{ color: c.onAccent, fontWeight: '700', fontSize: 15 }}>Get free SOL</Text>}
              </PressScale>
              <PressScale
                onPress={() => void openFaucet()}
                label="Use the Solana faucet"
                style={{ flex: 1, minHeight: 48, borderRadius: 14, borderCurve: 'continuous', backgroundColor: c.fill, alignItems: 'center', justifyContent: 'center' }}
              >
                <Text style={{ color: c.label, fontWeight: '600', fontSize: 15 }}>Solana faucet</Text>
              </PressScale>
            </View>
          </View>

          <View style={{ ...card, padding: 18, gap: 14 }}>
            <View style={{ flexDirection: 'row' }}>
              {stat('Profit / loss', `${net >= 0 ? '+' : ''}${(net / 1e9).toFixed(3)}`, net > 0 ? c.green : net < 0 ? c.red : c.label)}
              {stat('Win rate', rate === null ? 'n/a' : `${rate}%`)}
            </View>
            <View style={{ flexDirection: 'row' }}>
              {stat('Wins', String(wins), c.green)}
              {stat('Losses', String(losses), losses ? c.red : c.label)}
              {stat('Waiting', waiting.length ? `${waiting.length} (${(stakedWaiting / 1e9).toFixed(2)})` : '0')}
            </View>
          </View>

          <View style={{ ...card, padding: 18, gap: 10 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Ionicons name="search" size={18} color={c.accent} />
              <Text style={{ color: c.label, fontSize: 16, fontWeight: '700', flex: 1 }}>Research streak</Text>
              <Text style={{ color: c.label, fontSize: 20, fontWeight: '800', fontVariant: ['tabular-nums'] }}>
                {research.streak} {research.streak === 1 ? 'day' : 'days'}
              </Text>
            </View>
            <View style={{ height: 6, borderRadius: 3, backgroundColor: c.fill, overflow: 'hidden' }}>
              <View
                style={{
                  width: `${Math.min(100, (research.today / CHECKS_FOR_STREAK) * 100)}%`,
                  height: 6,
                  borderRadius: 3,
                  backgroundColor: research.today >= CHECKS_FOR_STREAK ? c.green : c.accent,
                }}
              />
            </View>
            <Text style={{ color: c.secondary, fontSize: 13 }}>
              {research.today >= CHECKS_FOR_STREAK
                ? `${research.today} coins checked today. Streak kept.`
                : `${research.today} of ${CHECKS_FOR_STREAK} coins checked today. Open a market or use Check a coin: research counts, bets don't.`}
            </Text>
          </View>
        </>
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

      {positions.length > 0 ? (
        <>
          <Section title="History" />
          <View style={{ ...card, overflow: 'hidden' }}>
            {positions.slice(0, 12).map((p, i) => {
              const color = p.result === 'won' ? c.green : p.result === 'lost' ? c.red : c.secondary
              const label =
                p.result === 'pending'
                  ? 'Waiting'
                  : p.result === 'won'
                    ? `Won +${((p.due - p.staked) / 1e9).toFixed(3)}`
                    : p.result === 'lost'
                      ? `Lost ${(p.staked / 1e9).toFixed(3)}`
                      : 'Refunded'
              return (
                <PressScale
                  key={p.marketId}
                  to={0.99}
                  onPress={() => void Linking.openURL(explorerTx(p.bets[0].sig))}
                  style={{ flexDirection: 'row', alignItems: 'center', minHeight: 52, paddingHorizontal: 16, borderTopWidth: i ? 0.5 : 0, borderTopColor: c.sep }}
                >
                  <Text style={{ color: c.label, fontSize: 16, flex: 1 }}>${p.symbol}</Text>
                  <Text style={{ color, fontWeight: '600', fontVariant: ['tabular-nums'] }}>{label}</Text>
                </PressScale>
              )
            })}
          </View>
        </>
      ) : null}

      <Section title="Leaderboard" />
      <View className="flex-row" style={{ backgroundColor: c.fill, borderRadius: 12, borderCurve: 'continuous', padding: 3 }}>
        {(['all', 'week'] as const).map((p) => (
          <PressScale
            key={p}
            onPress={() => setPeriod(p)}
            haptic
            to={0.98}
            style={{ flex: 1, minHeight: 36, alignItems: 'center', justifyContent: 'center', borderRadius: 10, borderCurve: 'continuous', backgroundColor: period === p ? c.card : 'transparent' }}
          >
            <Text style={{ color: period === p ? c.label : c.secondary, fontWeight: '600' }}>{p === 'week' ? 'This week' : 'All time'}</Text>
          </PressScale>
        ))}
      </View>
      {period === 'week' ? (
        <Text style={{ color: c.secondary, fontSize: 13, marginLeft: 4 }}>New season every Monday 00:00 UTC. Everyone starts at zero.</Text>
      ) : null}
      <View style={{ ...card, overflow: 'hidden' }}>
        {(lead?.leaders ?? []).length === 0 ? (
          <Text style={{ color: c.secondary, padding: 16 }}>
            {period === 'week' ? 'No settled bets this week yet. The board is open.' : 'No settled bets yet. Be the first on the board.'}
          </Text>
        ) : (
          lead!.leaders.slice(0, 10).map((l, i) => {
            const me = l.wallet === address
            return (
              <View
                key={l.wallet}
                style={{ flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 56, paddingHorizontal: 16, borderTopWidth: i ? 0.5 : 0, borderTopColor: c.sep }}
              >
                <Text style={{ color: c.secondary, width: 22, fontVariant: ['tabular-nums'] }}>{i + 1}</Text>
                <Identicon seed={l.wallet} size={32} />
                <Text style={{ color: me ? c.accent : c.label, fontSize: 16, flex: 1, fontWeight: me ? '700' : '400' }}>
                  {me ? (name || 'You') : short(l.wallet)}
                </Text>
                <Text style={{ color: l.net >= 0 ? c.green : c.red, fontWeight: '600', fontVariant: ['tabular-nums'] }}>
                  {l.net >= 0 ? '+' : ''}
                  {(l.net / 1e9).toFixed(2)}
                </Text>
              </View>
            )
          })
        )}
      </View>

      <View style={{ ...card, overflow: 'hidden', marginTop: 6 }}>
        <Row icon="settings-outline" title="Settings and play limits" onPress={() => router.push('/settings' as never)} />
        {kind === 'play' ? <Row icon="trash-outline" title="Reset play wallet" onPress={reset} /> : null}
      </View>

      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}
