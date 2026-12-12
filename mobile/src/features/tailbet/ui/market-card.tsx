import { useRouter } from 'expo-router'
import { Image, Pressable, Text, View } from 'react-native'

import type { MarketView } from '@/lib/api'
import { countdown, pct, usd } from '@/features/tailbet/util/format'
import { AMBER, Badge, GREEN, OddsBar, Panel, RED, useNow } from '@/features/tailbet/ui/parts'

export function MarketCard({ market }: { market: MarketView }) {
  const router = useRouter()
  const now = useNow()
  const left = market.deadline - now
  const open = market.status === 'open' && now < market.closesAt
  const retention = market.live?.retention ?? null
  const rugging = retention !== null && retention < 0.5
  const resolved = market.resolution

  return (
    <Pressable accessibilityRole="button" onPress={() => router.push(`/market/${market.id}` as never)}>
      <Panel>
        <View className="flex-row items-center gap-3">
          {market.image ? (
            <Image source={{ uri: market.image }} style={{ width: 40, height: 40, borderRadius: 20 }} />
          ) : (
            <View className="h-10 w-10 items-center justify-center rounded-full bg-neutral-200 dark:bg-neutral-800">
              <Text className="text-lg font-bold text-neutral-700 dark:text-neutral-200">
                {market.symbol.slice(0, 1)}
              </Text>
            </View>
          )}
          <View className="flex-1">
            <Text className="text-lg font-bold text-neutral-900 dark:text-white">${market.symbol}</Text>
            <Text className="text-xs text-neutral-500 dark:text-neutral-400">
              Started with {usd(market.l0)} liquidity
            </Text>
          </View>
          {resolved ? (
            <Badge
              color={resolved.outcome === 'Y' ? GREEN : resolved.outcome === 'N' ? RED : AMBER}
              text={resolved.outcome === 'Y' ? 'SURVIVED' : resolved.outcome === 'N' ? 'RUGGED' : 'VOID'}
            />
          ) : open ? (
            <Badge color={left < 120 ? RED : GREEN} text={countdown(left)} />
          ) : (
            <Badge color={AMBER} text="SETTLING" />
          )}
        </View>

        <OddsBar pYes={market.pools.pYes} />
        <View className="flex-row justify-between">
          <Text className="text-xs font-semibold" style={{ color: GREEN }}>
            Survives {pct(market.pools.pYes)} · pays {market.quoteYes.toFixed(2)}x
          </Text>
          <Text className="text-xs font-semibold" style={{ color: RED }}>
            Rugs {pct(market.pools.pNo)} · pays {market.quoteNo.toFixed(2)}x
          </Text>
        </View>

        {resolved?.autopsy ? (
          <Text className="text-sm text-neutral-700 dark:text-neutral-300">{resolved.autopsy}</Text>
        ) : retention !== null ? (
          <Text className="text-sm" style={{ color: rugging ? RED : GREEN }}>
            Liquidity now {pct(retention)} of start ({usd(market.live?.reserveUsd)})
          </Text>
        ) : (
          <Text className="text-sm text-neutral-500 dark:text-neutral-400">Waiting for a fresh CoinGecko reading…</Text>
        )}
        {market.mine.length > 0 ? (
          <Text className="text-xs font-semibold text-neutral-500 dark:text-neutral-400">
            You have {market.mine.length} bet{market.mine.length > 1 ? 's' : ''} here
          </Text>
        ) : null}
      </Panel>
    </Pressable>
  )
}
