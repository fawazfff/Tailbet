import Ionicons from '@expo/vector-icons/Ionicons'
import { useFocusEffect, useRouter } from 'expo-router'
import { useCallback, useState } from 'react'
import { RefreshControl, ScrollView, Text, View } from 'react-native'
import { useSafeAreaInsets } from 'react-native-safe-area-context'

import { useWatchlist } from '@/features/tailbet/data-access/watchlist'
import { usePlayer } from '@/features/play/use-player'
import { useMarkets } from '@/features/tailbet/data-access/queries'
import { MarketCard } from '@/features/tailbet/ui/market-card'
import { RugRadar } from '@/features/tailbet/ui/rug-radar'
import { PressScale } from '@/features/tailbet/ui/motion'
import { CoingeckoCredit, GREEN } from '@/features/tailbet/ui/parts'
import { useColors } from '@/features/tailbet/ui/theme'
import { useGetBalance } from '@/features/wallet/data-access/use-get-balance'
import { sol } from '@/features/tailbet/util/format'
import { API_URL } from '@/lib/api'

function Balance({ address }: { address: NonNullable<ReturnType<typeof usePlayer>['address']> }) {
  const c = useColors()
  const { data } = useGetBalance(address)
  return (
    <View style={{ backgroundColor: c.fill, borderRadius: 20, paddingHorizontal: 12, minHeight: 36, justifyContent: 'center' }}>
      <Text style={{ color: c.label, fontWeight: '600', fontVariant: ['tabular-nums'] }}>{data ? sol(Number(data.value), 2) : '...'}</Text>
    </View>
  )
}

export function TailbetFeatureMarkets() {
  const c = useColors()
  const router = useRouter()
  const insets = useSafeAreaInsets()
  const { address } = usePlayer()
  const { data, error, isLoading, refetch, isRefetching } = useMarkets(address)
  useFocusEffect(
    useCallback(() => {
      void refetch()
    }, [refetch]),
  )
  const [tab, setTab] = useState<'live' | 'starred' | 'settled'>('live')
  const open = data?.markets.filter((m) => m.status !== 'resolved') ?? []
  const done = data?.markets.filter((m) => m.status === 'resolved') ?? []
  const watch = useWatchlist()
  const starred = (data?.markets ?? []).filter((m) => watch.includes(m.baseToken))
  const list = tab === 'live' ? open : tab === 'starred' ? starred : done

  return (
    <ScrollView
      style={{ flex: 1, backgroundColor: c.bg }}
      contentContainerStyle={{ gap: 14, paddingHorizontal: 16, paddingTop: insets.top + 12, paddingBottom: 120 }}
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      <View className="flex-row items-center justify-between">
        <Text style={{ color: c.label, fontSize: 34, fontWeight: '800', letterSpacing: -0.8 }}>Markets</Text>
        <View className="flex-row items-center gap-2">
          <View className="h-2 w-2 rounded-full" style={{ backgroundColor: error ? c.red : GREEN }} />
          {address ? <Balance address={address} /> : null}
        </View>
      </View>

      <PressScale
        onPress={() => router.push('/check' as never)}
        label="Check a coin"
        style={{ flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: c.fill, borderRadius: 14, borderCurve: 'continuous', minHeight: 44, paddingHorizontal: 12 }}
      >
        <Ionicons name="search" size={18} color={c.secondary} />
        <Text style={{ color: c.secondary, fontSize: 16 }}>Check any coin: paste, scan or share</Text>
      </PressScale>

      <View className="flex-row" style={{ backgroundColor: c.fill, borderRadius: 12, borderCurve: 'continuous', padding: 3 }}>
        {(['live', 'starred', 'settled'] as const).map((t) => (
          <PressScale
            key={t}
            onPress={() => setTab(t)}
            haptic
            to={0.98}
            style={{ flex: 1, minHeight: 36, alignItems: 'center', justifyContent: 'center', borderRadius: 10, borderCurve: 'continuous', backgroundColor: tab === t ? c.card : 'transparent' }}
          >
            <Text style={{ color: tab === t ? c.label : c.secondary, fontWeight: '600' }}>
              {t === 'live' ? `Live (${open.length})` : t === 'starred' ? `Starred (${starred.length})` : `Settled (${done.length})`}
            </Text>
          </PressScale>
        ))}
      </View>

      {tab === 'live' ? <RugRadar radar={data?.radar} /> : null}

      <CoingeckoCredit className="self-start" />

      {!API_URL ? <Text style={{ color: c.red }}>No backend configured in this build.</Text> : null}
      {error ? (
        <View style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous', padding: 16, gap: 8 }}>
          <Text style={{ color: c.red, fontWeight: '700' }}>Could not load markets</Text>
          <Text style={{ color: c.secondary }}>{error.message}</Text>
          <PressScale onPress={() => void refetch()} style={{ minHeight: 44, borderRadius: 12, backgroundColor: c.accent, alignItems: 'center', justifyContent: 'center' }}>
            <Text style={{ color: c.onAccent, fontWeight: '700' }}>Try again</Text>
          </PressScale>
        </View>
      ) : null}
      {isLoading ? <Text style={{ color: c.secondary, textAlign: 'center' }}>Looking for new coins</Text> : null}

      {list.map((m, i) => (
        <MarketCard key={m.id} market={m} index={i} />
      ))}

      {data && list.length === 0 && !isLoading ? (
        <Text style={{ color: c.secondary, textAlign: 'center', paddingVertical: 32 }}>
          {tab === 'live' ? 'No open markets right now. A new one opens every few minutes.' : tab === 'starred' ? 'Tap the star on a coin to watch it. You get an alert if it starts dumping.' : 'Nothing settled yet.'}
        </Text>
      ) : null}

      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}
