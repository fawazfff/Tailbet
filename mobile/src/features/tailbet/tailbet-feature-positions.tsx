import * as Haptics from 'expo-haptics'
import { useRouter } from 'expo-router'
import { useMobileWallet } from '@wallet-ui/react-native-kit'
import { useEffect, useMemo, useRef } from 'react'
import { Pressable, RefreshControl, ScrollView, Share, Text, View } from 'react-native'

import { usePositions } from '@/features/tailbet/data-access/queries'
import { AMBER, Badge, CoingeckoCredit, GREEN, Panel, RED, Stat } from '@/features/tailbet/ui/parts'
import { sol } from '@/features/tailbet/util/format'
import { useGetPrimarySkrDomain } from '@/features/wallet/data-access/use-get-primary-skr-domain'
import { useHasSeekerGenesisToken } from '@/features/wallet/data-access/use-has-seeker-genesis-token'
import { WalletUiConnectButton } from '@/features/wallet/ui/wallet-ui-connect-button'
import type { Position } from '@/lib/api'

function SeekerLine({ address }: { address: Parameters<typeof useGetPrimarySkrDomain>[0] }) {
  const { data: skr } = useGetPrimarySkrDomain(address)
  const { data: genesis } = useHasSeekerGenesisToken(address)
  if (!skr && !genesis) return null
  return (
    <View className="flex-row items-center gap-2">
      {skr ? <Text className="font-semibold text-neutral-900 dark:text-white">{skr}</Text> : null}
      {genesis ? <Badge color={GREEN} text="SEEKER GENESIS HOLDER" /> : null}
    </View>
  )
}

export function TailbetFeaturePositions() {
  const { account, connect } = useMobileWallet()
  const router = useRouter()
  const { data, refetch, isRefetching, error } = usePositions(account?.address)
  const positions = useMemo(() => data?.positions ?? [], [data])
  const celebrated = useRef(new Set<string>())

  // The payout thud: felt in the hand the first time a win shows up.
  useEffect(() => {
    for (const p of positions) {
      if (p.result === 'won' && p.paid > 0 && !celebrated.current.has(p.marketId)) {
        celebrated.current.add(p.marketId)
        void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
        void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy)
      }
    }
  }, [positions])

  if (!account) {
    return (
      <View className="flex-1 justify-center gap-4 bg-white p-6 dark:bg-black">
        <Text className="text-2xl font-bold text-neutral-900 dark:text-white">Your bets</Text>
        <Text className="text-neutral-600 dark:text-neutral-300">
          Connect your wallet to see your bets and payouts.
        </Text>
        <WalletUiConnectButton connect={connect} size="lg">
          Connect Wallet
        </WalletUiConnectButton>
      </View>
    )
  }

  const settled = positions.filter((p) => p.result !== 'pending')
  const wins = settled.filter((p) => p.result === 'won').length
  const losses = settled.filter((p) => p.result === 'lost').length
  const net = settled.reduce((s, p) => s + (p.result === 'refunded' ? 0 : p.due - p.staked), 0)

  return (
    <ScrollView
      className="flex-1 bg-white dark:bg-black"
      contentContainerClassName="gap-4 px-4 pb-10 pt-2"
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      <SeekerLine address={account.address} />
      <Panel>
        <Text className="font-bold text-neutral-900 dark:text-white">Your record</Text>
        <View className="flex-row gap-3">
          <Stat label="Wins" tone="good" value={String(wins)} />
          <Stat label="Losses" tone={losses ? 'bad' : undefined} value={String(losses)} />
          <Stat
            label="Net (play SOL)"
            tone={net >= 0 ? 'good' : 'bad'}
            value={`${net >= 0 ? '+' : ''}${(net / 1e9).toFixed(3)}`}
          />
        </View>
      </Panel>

      {error ? <Text className="text-red-500">{error.message}</Text> : null}
      {positions.length === 0 ? (
        <Panel>
          <Text className="font-semibold text-neutral-900 dark:text-white">No bets yet</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            Open a market and back survives or rugs.
          </Text>
        </Panel>
      ) : null}

      {positions.map((p) => (
        <PositionCard key={p.marketId} p={p} onOpen={() => router.push(`/market/${p.marketId}` as never)} />
      ))}
      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}

function PositionCard({ p, onOpen }: { p: Position; onOpen: () => void }) {
  const color = p.result === 'won' ? GREEN : p.result === 'lost' ? RED : p.result === 'refunded' ? AMBER : '#71717A'
  const label = p.result === 'pending' ? 'LIVE' : p.result.toUpperCase()
  return (
    <Pressable accessibilityRole="button" onPress={onOpen}>
      <Panel>
        <View className="flex-row items-center justify-between">
          <Text className="text-lg font-bold text-neutral-900 dark:text-white">${p.symbol}</Text>
          <Badge color={color} text={label} />
        </View>
        {p.bets.map((b) => (
          <Text key={b.sig} className="text-sm text-neutral-700 dark:text-neutral-300">
            {sol(b.lamports)} on {b.side === 'Y' ? 'survives' : 'rugs'}
            {b.late ? ' (late, refunded)' : ''}
          </Text>
        ))}
        {p.result !== 'pending' ? (
          <Text className="text-sm font-semibold" style={{ color }}>
            {p.result === 'won'
              ? `Won ${sol(p.due)} (paid ${sol(p.paid)})`
              : p.result === 'refunded'
                ? `Refunded ${sol(p.due)}`
                : `Lost ${sol(p.staked)}`}
          </Text>
        ) : null}
        {p.autopsy ? <Text className="text-xs text-neutral-500 dark:text-neutral-400">{p.autopsy}</Text> : null}
        {p.result === 'won' ? (
          <Pressable
            accessibilityRole="button"
            onPress={() =>
              void Share.share({
                message: `Called it on $${p.symbol}. ${p.autopsy ?? ''} Tailbet on Solana. Data by Coingecko API.`,
              })
            }
          >
            <Text className="text-sm font-semibold" style={{ color: GREEN }}>
              Share the win
            </Text>
          </Pressable>
        ) : null}
      </Panel>
    </Pressable>
  )
}
