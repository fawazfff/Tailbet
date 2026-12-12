import { useMobileWallet } from '@wallet-ui/react-native-kit'
import { useEffect } from 'react'
import { RefreshControl, ScrollView, Text, View } from 'react-native'

import { MarketCard } from '@/features/tailbet/ui/market-card'
import { CoingeckoCredit, Panel } from '@/features/tailbet/ui/parts'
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
      contentContainerClassName="gap-4 px-4 pb-10 pt-2"
      refreshControl={<RefreshControl onRefresh={() => void refetch()} refreshing={isRefetching} />}
    >
      <View className="gap-1">
        <Text className="text-3xl font-extrabold text-neutral-900 dark:text-white">Will it survive?</Text>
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
    </ScrollView>
  )
}
