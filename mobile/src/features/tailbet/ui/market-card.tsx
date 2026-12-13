import Ionicons from '@expo/vector-icons/Ionicons'
import { useRouter } from 'expo-router'
import { toggleWatch, useWatchlist } from '@/features/tailbet/data-access/watchlist'
import { Text, View } from 'react-native'
import Animated, { FadeInDown, LinearTransition } from 'react-native-reanimated'

import type { MarketView } from '@/lib/api'
import { countdown, pct, usd } from '@/features/tailbet/util/format'
import { AMBER, Badge, CoinAvatar, GREEN, RED, RetentionGauge, useNow } from '@/features/tailbet/ui/parts'
import { PressScale } from '@/features/tailbet/ui/motion'
import { useColors } from '@/features/tailbet/ui/theme'

function SideButton({ label, quote, color, ink, onPress }: { label: string; quote: number; color: string; ink: string; onPress: () => void }) {
  return (
    <PressScale
      onPress={onPress}
      label={`${label} pays ${quote.toFixed(2)} times`}
      style={{ flex: 1, minHeight: 52, borderRadius: 14, borderCurve: 'continuous', backgroundColor: `${color}26`, alignItems: 'center', justifyContent: 'center' }}
    >
      <Text style={{ color: ink, fontWeight: '700', fontSize: 15 }}>{label}</Text>
      {quote > 0 ? <Text style={{ color: ink, fontSize: 13, fontVariant: ['tabular-nums'] }}>pays {quote.toFixed(2)}x</Text> : null}
    </PressScale>
  )
}

export function MarketCard({ market, index = 0 }: { market: MarketView; index?: number }) {
  const router = useRouter()
  const c = useColors()
  const now = useNow()
  const left = market.deadline - now
  const open = market.status === 'open' && now < market.closesAt - 20
  const retention = market.live?.retention ?? null
  const resolved = market.resolution
  const watch = useWatchlist()
  const starred = watch.includes(market.baseToken)
  const go = () => router.push(`/market/${market.id}` as never)

  return (
    <Animated.View entering={FadeInDown.delay(Math.min(index, 8) * 40).duration(260)} layout={LinearTransition.springify().damping(30)}>
      <PressScale
        onPress={go}
        to={0.985}
        style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous', padding: 16, gap: 14 }}
      >
        <View className="flex-row items-center gap-3">
          <CoinAvatar uri={market.image} symbol={market.symbol} />
          <View className="flex-1">
            <Text style={{ color: c.label, fontSize: 17, fontWeight: '700' }}>${market.symbol}</Text>
            <Text style={{ color: c.secondary, fontSize: 13 }}>Keeps half its liquidity?</Text>
          </View>
          <PressScale onPress={() => toggleWatch(market.baseToken)} label="Watch this coin" style={{ minWidth: 36, minHeight: 36, alignItems: 'center', justifyContent: 'center' }}>
            <Ionicons name={starred ? 'star' : 'star-outline'} size={20} color={starred ? AMBER : c.secondary} />
          </PressScale>
          {resolved ? (
            <Badge
              color={resolved.outcome === 'Y' ? GREEN : resolved.outcome === 'N' ? RED : AMBER}
              text={resolved.outcome === 'Y' ? 'Survived' : resolved.outcome === 'N' ? 'Rugged' : 'Void'}
            />
          ) : (
            <View style={{ alignItems: 'flex-end' }}>
              <Text style={{ color: c.label, fontSize: 28, fontWeight: '700', fontVariant: ['tabular-nums'], letterSpacing: -0.5 }}>
                {pct(market.pools.pYes)}
              </Text>
              <Text style={{ color: c.secondary, fontSize: 12 }}>{open ? `survives, ${countdown(left)}` : 'settling'}</Text>
            </View>
          )}
        </View>

        <RetentionGauge
          retention={resolved ? (resolved.finalReserve ?? 0) / Math.max(1, market.l0) : retention}
          resolved={!!resolved}
        />
        <Text style={{ color: c.secondary, fontSize: 13 }}>
          {resolved?.autopsy ??
            (retention === null ? 'Waiting for a fresh CoinGecko reading' : `${usd(market.live?.reserveUsd)} liquidity now, ${usd(market.l0)} at launch`)}
        </Text>

        {resolved ? null : (
          <View className="flex-row gap-3">
            <SideButton label="Survives" quote={market.bettors > 0 ? market.quoteYes : 0} color={GREEN} ink={c.green} onPress={go} />
            <SideButton label="Rugs" quote={market.bettors > 0 ? market.quoteNo : 0} color={RED} ink={c.red} onPress={go} />
          </View>
        )}
        {market.mine.length > 0 ? (
          <Text style={{ color: c.accent, fontSize: 13, fontWeight: '600' }}>
            You have {market.mine.length} bet{market.mine.length > 1 ? 's' : ''} here
          </Text>
        ) : null}
      </PressScale>
    </Animated.View>
  )
}
