import { useMobileWallet } from '@wallet-ui/react-native-kit'
import { useEffect } from 'react'
import { Linking, Pressable, RefreshControl, ScrollView, Text, View } from 'react-native'

import { MarketCard } from '@/features/tailbet/ui/market-card'
import { CoingeckoCredit, Panel } from '@/features/tailbet/ui/parts'
import { PhoneFeatures } from '@/features/tailbet/ui/phone-features'
import { PlayMoneyBanner } from '@/features/tailbet/ui/play-money-banner'
import { useMarkets } from '@/features/tailbet/data-access/queries'
import { WalletUiConnectButton } from '@/features/wallet/ui/wallet-ui-connect-button'
import { API_URL } from '@/lib/api'
import { refreshWidget } from '@/widget/widget-task-handler'

export function TailbetFeatureMarkets() {
  const { account, connect } = useMobileWallet()
  const { data, error, isLoading, refetch, isRefetching } = useMarkets(account?.address)
  useEffect(() => {
    if (data) void refreshWidget(data.markets)
  }, [data])
  const open = data?.markets.filter((m) => m.status !== 'resolved') ?? []
  const done = data?.markets.filter((m) => m.status === 'resolved') ?? []

  return (
    <ScrollView
      className="flex-1 bg-white dark:bg-black"
      contentContainerClassName="gap-5 px-5 pb-12 pt-4"
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      <View className="gap-1">
        <Text className="text-4xl font-extrabold tracking-tight text-neutral-900 dark:text-white">Will it survive?</Text>
        <Text className="text-base text-neutral-600 dark:text-neutral-300">
          Brand-new Solana coins, live from CoinGecko. Bet whether each one keeps its liquidity. Bet it rugs and you
          hedge your bag.
        </Text>
      </View>

      {account ? (
        <PlayMoneyBanner address={account.address} />
      ) : (
        <Panel>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            Connect a wallet to bet. Everything here uses devnet play money.
          </Text>
          <WalletUiConnectButton connect={connect} size="lg">
            Connect Wallet
          </WalletUiConnectButton>
        </Panel>
      )}

      {!account ? (
        <Panel>
          <Text className="font-semibold text-neutral-900 dark:text-white">New here? Three taps</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            1. Tap Connect Wallet and approve. Seeker has a wallet built in. On other phones install the free Solflare
            wallet first (in Solflare, turn on Testnet mode and choose Devnet).{'\n'}
            2. Tap Get play SOL. It is free devnet money, not real money.{'\n'}
            3. Open any market and tap Survives or Rugs.
          </Text>
          <Pressable
            accessibilityRole="link"
            onPress={() => void Linking.openURL('https://play.google.com/store/apps/details?id=com.solflare.mobile')}
          >
            <Text className="text-sm font-semibold text-purple-500">Get the Solflare wallet</Text>
          </Pressable>
        </Panel>
      ) : null}

      <PhoneFeatures />

      {!API_URL ? (
        <Panel>
          <Text className="font-semibold text-red-500">No backend configured</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            This build was made without EXPO_PUBLIC_API_URL, so it cannot load markets.
          </Text>
        </Panel>
      ) : null}

      {error ? (
        <Panel>
          <Text className="font-semibold text-red-500">Could not load markets</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">{error.message}</Text>
          <Pressable
            accessibilityRole="button"
            className="items-center rounded-2xl bg-green-500 py-3"
            onPress={() => void refetch()}
          >
            <Text className="font-bold text-black">Try again</Text>
          </Pressable>
        </Panel>
      ) : null}

      {isLoading ? <Text className="text-center text-neutral-500">Scanning for new coins…</Text> : null}

      {open.length > 0 ? (
        <Text className="text-lg font-bold text-neutral-900 dark:text-white">Live markets</Text>
      ) : null}
      {open.map((m) => (
        <MarketCard key={m.id} market={m} />
      ))}

      {data && open.length === 0 && !isLoading ? (
        <Panel>
          <Text className="font-semibold text-neutral-900 dark:text-white">No open markets right now</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">
            New ones appear as fresh pools launch. Pull down to refresh in a moment.
          </Text>
        </Panel>
      ) : null}

      {done.length > 0 ? (
        <Text className="text-lg font-bold text-neutral-900 dark:text-white">Just settled</Text>
      ) : null}
      {done.map((m) => (
        <MarketCard key={m.id} market={m} />
      ))}

      <CoingeckoCredit className="pt-2" />
      <Text className="text-center text-xs text-neutral-500 dark:text-neutral-600">Server: {API_URL.replace(/^https?:\/\//, '') || 'not set'}</Text>
    </ScrollView>
  )
}
