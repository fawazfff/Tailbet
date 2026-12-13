import * as Haptics from 'expo-haptics'
import { useFocusEffect, useRouter } from 'expo-router'
import { useCallback, useEffect, useMemo, useRef } from 'react'
import { RefreshControl, ScrollView, Text, View } from 'react-native'
import Animated, { FadeInDown } from 'react-native-reanimated'
import { useSafeAreaInsets } from 'react-native-safe-area-context'

import { ConnectPanel } from '@/features/play/connect-panel'
import { usePlayer } from '@/features/play/use-player'
import { usePositions } from '@/features/tailbet/data-access/queries'
import { PressScale } from '@/features/tailbet/ui/motion'
import { CoingeckoCredit } from '@/features/tailbet/ui/parts'
import { useColors } from '@/features/tailbet/ui/theme'
import { sol } from '@/features/tailbet/util/format'
import type { Position } from '@/lib/api'

export function TailbetFeaturePositions() {
  const c = useColors()
  const insets = useSafeAreaInsets()
  const { address } = usePlayer()
  const router = useRouter()
  const { data, refetch, isRefetching, error } = usePositions(address)
  useFocusEffect(
    useCallback(() => {
      void refetch()
    }, [refetch]),
  )
  const positions = useMemo(() => data?.positions ?? [], [data])
  const celebrated = useRef(new Set<string>())

  // The payout thud: felt in the hand the first time a win shows up.
  useEffect(() => {
    for (const p of positions) {
      if (p.result === 'won' && p.paid > 0 && !celebrated.current.has(p.marketId)) {
        celebrated.current.add(p.marketId)
        void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
      }
    }
  }, [positions])

  const waiting = positions.filter((p) => p.result === 'pending')
  const settled = positions.filter((p) => p.result !== 'pending')

  return (
    <ScrollView
      style={{ flex: 1, backgroundColor: c.bg }}
      contentContainerStyle={{ gap: 12, paddingHorizontal: 16, paddingTop: insets.top + 12, paddingBottom: 120 }}
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      <Text style={{ color: c.label, fontSize: 34, fontWeight: '800', letterSpacing: -0.8 }}>My bets</Text>

      {!address ? <ConnectPanel title="See your bets" /> : null}
      {error ? <Text style={{ color: c.red }}>{error.message}</Text> : null}

      {address && positions.length === 0 ? (
        <Text style={{ color: c.secondary, paddingVertical: 24 }}>
          No bets yet. Open a market on the Markets tab and back Survives or Rugs.
        </Text>
      ) : null}

      {waiting.length > 0 ? <Text style={{ color: c.secondary, fontWeight: '600' }}>Waiting for the result</Text> : null}
      {waiting.map((p, i) => (
        <PositionCard key={p.marketId} p={p} index={i} onOpen={() => router.push(`/market/${p.marketId}` as never)} />
      ))}
      {settled.length > 0 ? <Text style={{ color: c.secondary, fontWeight: '600' }}>Settled</Text> : null}
      {settled.map((p, i) => (
        <PositionCard key={p.marketId} p={p} index={i} onOpen={() => router.push(`/market/${p.marketId}` as never)} />
      ))}
      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}

function PositionCard({ p, index, onOpen }: { p: Position; index: number; onOpen: () => void }) {
  const c = useColors()
  const color = p.result === 'won' ? c.green : p.result === 'lost' ? c.red : c.secondary
  const headline =
    p.result === 'pending'
      ? 'Waiting for the result'
      : p.result === 'won'
        ? `Won +${sol(p.due - p.staked)}`
        : p.result === 'refunded'
          ? `Refunded ${sol(p.due)}`
          : `Lost ${sol(p.staked)}`
  return (
    <Animated.View entering={FadeInDown.delay(Math.min(index, 8) * 40).duration(260)}>
      <PressScale
        onPress={onOpen}
        to={0.985}
        style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous', padding: 16, gap: 6 }}
      >
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
          <Text style={{ color: c.label, fontSize: 18, fontWeight: '700' }}>${p.symbol}</Text>
          <Text style={{ color, fontWeight: '700', fontVariant: ['tabular-nums'] }}>{headline}</Text>
        </View>
        {p.bets.map((b) => (
          <Text key={b.sig} style={{ color: c.secondary, fontSize: 14 }}>
            {sol(b.lamports)} on {b.side === 'Y' ? 'survives' : 'rugs'}
            {b.late ? ' (too late, refunded)' : ''}
          </Text>
        ))}
        {p.result === 'won' ? (
          <Text style={{ color: c.secondary, fontSize: 13 }}>
            {p.paid >= p.due ? `Paid to your wallet: ${sol(p.paid)}` : 'Payout on its way'}
          </Text>
        ) : null}
        {p.autopsy ? <Text style={{ color: c.secondary, fontSize: 13 }}>{p.autopsy}</Text> : null}
      </PressScale>
    </Animated.View>
  )
}
