import { useState } from 'react'
import { Pressable, RefreshControl, ScrollView, Text, View } from 'react-native'

import { ConnectPanel } from '@/features/play/connect-panel'
import { usePlayer } from '@/features/play/use-player'
import { useMarkets } from '@/features/tailbet/data-access/queries'
import { MarketCard } from '@/features/tailbet/ui/market-card'
import { CoingeckoCredit, GREEN, Panel } from '@/features/tailbet/ui/parts'
import { PhoneFeatures } from '@/features/tailbet/ui/phone-features'
import { PlayMoneyBanner } from '@/features/tailbet/ui/play-money-banner'
import { API_URL } from '@/lib/api'

export function TailbetFeatureMarkets() {
  const { address } = usePlayer()
  const { data, error, isLoading, refetch, isRefetching, dataUpdatedAt } = useMarkets(address)
  const [tab, setTab] = useState<'live' | 'settled'>('live')
  const open = data?.markets.filter((m) => m.status !== 'resolved') ?? []
  const done = data?.markets.filter((m) => m.status === 'resolved') ?? []
  const list = tab === 'live' ? open : done

  return (
    <ScrollView
      className="flex-1 bg-white dark:bg-black"
      contentContainerClassName="gap-4 px-4 pb-12 pt-3"
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      {address ? <PlayMoneyBanner address={address} /> : <ConnectPanel title="Bet on new Solana coins" />}

      <View className="flex-row items-center justify-between">
        <View className="flex-row gap-2">
          {(['live', 'settled'] as const).map((t) => (
            <Pressable
              key={t}
              accessibilityRole="button"
              className="min-h-11 justify-center rounded-full px-4"
              onPress={() => setTab(t)}
              style={{ backgroundColor: tab === t ? GREEN : 'rgba(113,113,122,0.2)' }}
            >
              <Text className="font-semibold" style={{ color: tab === t ? '#000' : '#A1A1AA' }}>
                {t === 'live' ? `Live ${open.length}` : `Settled ${done.length}`}
              </Text>
            </Pressable>
          ))}
        </View>
        <View className="flex-row items-center gap-1.5">
          <View className="h-2 w-2 rounded-full" style={{ backgroundColor: error ? '#EF4444' : GREEN }} />
          <Text className="text-xs text-neutral-500 dark:text-neutral-400">
            {error ? 'Offline' : dataUpdatedAt ? 'Live, updates every 4s' : 'Connecting'}
          </Text>
        </View>
      </View>

      {!API_URL ? (
        <Panel>
          <Text className="font-semibold text-red-500">No backend configured</Text>
        </Panel>
      ) : null}

      {error ? (
        <Panel>
          <Text className="font-semibold text-red-500">Could not load markets</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">{error.message}</Text>
          <Pressable
            accessibilityRole="button"
            className="min-h-11 items-center justify-center rounded-2xl bg-green-500"
            onPress={() => void refetch()}
          >
            <Text className="font-bold text-black">Try again</Text>
          </Pressable>
        </Panel>
      ) : null}

      {isLoading ? <Text className="text-center text-neutral-500">Scanning for new coins…</Text> : null}

      {list.map((m) => (
        <MarketCard key={m.id} market={m} />
      ))}

      {data && list.length === 0 && !isLoading ? (
        <Panel>
          <Text className="font-semibold text-neutral-900 dark:text-white">
            {tab === 'live' ? 'No open markets right now' : 'Nothing settled yet'}
          </Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            A new market opens every few minutes as fresh coins launch.
          </Text>
        </Panel>
      ) : null}

      <PhoneFeatures />
      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}
