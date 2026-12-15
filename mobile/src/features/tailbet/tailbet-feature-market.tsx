import { useQueryClient } from '@tanstack/react-query'
import * as Haptics from 'expo-haptics'
import { useLocalSearchParams } from 'expo-router'
import * as Clipboard from 'expo-clipboard'
import { usePlayer } from '@/features/play/use-player'
import { checkLimit, recordCheck, recordStake, usePlayLimits } from '@/features/play/habits-store'
import { useToast } from 'heroui-native/toast'
import { useEffect, useState } from 'react'
import { ActivityIndicator, Alert, Linking, Pressable, ScrollView, Share, Text, View } from 'react-native'

import { useAppCluster } from '@/features/cluster/data-access/cluster-provider'
import { scheduleResultReminder } from '@/features/tailbet/data-access/notify'
import { useMarkets, usePositions } from '@/features/tailbet/data-access/queries'
import {
  AMBER,
  Badge,
  CoingeckoCredit,
  CoinAvatar,
  GREEN,
  OddsBar,
  Panel,
  RED,
  Stat,
  explorerTx,
  useNow,
} from '@/features/tailbet/ui/parts'
import Ionicons from '@expo/vector-icons/Ionicons'
import { toggleWatch, useWatchlist } from '@/features/tailbet/data-access/watchlist'
import { ConfirmSheet } from '@/features/tailbet/ui/confirm-sheet'
import { RiskCard } from '@/features/tailbet/ui/risk-card'
import { ShareWin } from '@/features/tailbet/ui/win-card'
import { PriceChart } from '@/features/tailbet/ui/price-chart'
import { PlayMoneyBanner } from '@/features/tailbet/ui/play-money-banner'
import { LAMPORTS_PER_SOL, countdown, pct, sol, usd } from '@/features/tailbet/util/format'
import { formatError } from '@/features/wallet/util/format-error'
import type { Side } from '@/lib/api'

const STAKES = [0.01, 0.05, 0.1, 0.25]

export function TailbetFeatureMarket() {
  const { id } = useLocalSearchParams<{ id: string }>()
  const player = usePlayer()
  const account = player.address
  const { client, cluster } = useAppCluster()
  const { data, refetch } = useMarkets(account)
  const { toast } = useToast()
  const qc = useQueryClient()
  const now = useNow()
  const [stake, setStake] = useState(0.05)
  const [busy, setBusy] = useState<Side | null>(null)
  const [pendingSide, setPendingSide] = useState<Side | null>(null)
  const watch = useWatchlist()
  const { data: posData } = usePositions(account)

  const market = data?.markets.find((m) => m.id === id)
  const left = market ? market.deadline - now : 0
  const open = !!market && market.status === 'open' && now < market.closesAt - 20

  // A heartbeat in your hand as the deadline closes in. Only works on a phone.
  useEffect(() => {
    if (!open || left > 60) return
    const t = setInterval(
      () => void Haptics.impactAsync(left < 15 ? Haptics.ImpactFeedbackStyle.Heavy : Haptics.ImpactFeedbackStyle.Light),
      left < 15 ? 700 : 1400,
    )
    return () => clearInterval(t)
  }, [open, left <= 60, left < 15]) // eslint-disable-line react-hooks/exhaustive-deps

  // opening a coin counts toward your research streak
  const token = market?.baseToken
  useEffect(() => {
    if (token) recordCheck(token)
  }, [token])
  const limits = usePlayLimits()

  if (!market) {
    return (
      <View className="flex-1 items-center justify-center bg-white p-6 dark:bg-black">
        <ActivityIndicator />
        <Text className="mt-3 text-neutral-500">Loading market…</Text>
      </View>
    )
  }

  const stakeLamports = Math.round(stake * LAMPORTS_PER_SOL)
  const multiple = (side: Side) => {
    const mine = side === 'Y' ? market.pools.yes : market.pools.no
    return (market.pools.yes + market.pools.no + stakeLamports) / (mine + stakeLamports)
  }
  const retention = market.live?.retention ?? null
  const myPos = posData?.positions.find((p) => p.marketId === market.id)

  async function bet(side: Side) {
    if (!data || !market) return
    setBusy(side)
    try {
      if (!account) await player.startPlaying()
      await player.bet({ client, escrow: data.escrow, marketId: market.id, side, stakeLamports })
      recordStake(stakeLamports)
      void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
      void scheduleResultReminder(market.symbol, market.deadline).catch(() => undefined)
      toast.show({
        label: 'Bet placed',
        description: `${sol(stakeLamports)} on ${side === 'Y' ? 'survives' : 'rugs'}. We will buzz you when it settles.`,
        variant: 'success',
      })
      // the server reads bets from the chain, so give the chain a moment before refreshing
      setTimeout(() => {
        void refetch()
        void qc.invalidateQueries({ queryKey: ['tb-positions'] })
        void qc.invalidateQueries({ queryKey: ['get-balance'] })
      }, 2500)
    } catch (e) {
      toast.show({ label: 'Bet not placed', description: formatError(e), variant: 'danger' })
    } finally {
      setBusy(null)
      setPendingSide(null)
    }
  }

  /** Your own daily limit (set in Settings) is checked before the confirm sheet opens. */
  function tryBet(side: Side) {
    const r = checkLimit(stakeLamports)
    if (r.ok) return setPendingSide(side)
    Alert.alert(
      'Daily limit reached',
      `You set a daily limit of ${r.limitSol} SOL. ${
        r.leftLamports > 0 ? `You can still stake ${sol(r.leftLamports)} today.` : 'It resets at midnight UTC.'
      } You can change it in Settings.`,
    )
  }

  const resolved = market.resolution
  const tone = resolved ? (resolved.outcome === 'Y' ? GREEN : resolved.outcome === 'N' ? RED : AMBER) : GREEN

  return (
    <ScrollView className="flex-1 bg-[#F2F2F7] dark:bg-black" contentContainerClassName="gap-4 px-4 pb-28 pt-2">
      <View className="flex-row items-start justify-between gap-3">
        <View className="flex-1 gap-1">
          <View className="flex-row items-center gap-3">
            <CoinAvatar uri={market.image} symbol={market.symbol} size={48} />
            <Pressable accessibilityRole="button" accessibilityLabel="Watch this coin" hitSlop={12} onPress={() => { void Haptics.selectionAsync(); toggleWatch(market.baseToken) }}>
              <Ionicons name={watch.includes(market.baseToken) ? 'star' : 'star-outline'} size={24} color={watch.includes(market.baseToken) ? AMBER : '#8E8E93'} />
            </Pressable>
            <Text className="text-3xl font-extrabold text-neutral-900 dark:text-white">${market.symbol}</Text>
          </View>
          <Text className="text-base text-neutral-600 dark:text-neutral-300">{market.question}</Text>
        </View>
        {resolved ? (
          <Badge
            color={tone}
            text={resolved.outcome === 'Y' ? 'SURVIVED' : resolved.outcome === 'N' ? 'RUGGED' : 'VOID'}
          />
        ) : open ? (
          <Badge color={left < 120 ? RED : GREEN} text={countdown(left)} />
        ) : (
          <Badge color={AMBER} text="SETTLING" />
        )}
      </View>

      <Panel>
        <OddsBar pYes={market.pools.pYes} height={14} />
        <View className="flex-row justify-between">
          <Text className="font-semibold" style={{ color: GREEN }}>
            Survives {pct(market.pools.pYes)}
          </Text>
          <Text className="font-semibold" style={{ color: RED }}>
            Rugs {pct(market.pools.pNo)}
          </Text>
        </View>
        <Text className="text-xs text-neutral-500 dark:text-neutral-400">
          Crowd odds. Pool: {sol(market.pools.yes + market.pools.no, 2)} including {sol(market.seed * 2, 2)} of house
          liquidity. {market.bettors} player{market.bettors === 1 ? '' : 's'}.
        </Text>
      </Panel>

      <Panel>
        <PriceChart pool={market.pool} />
      </Panel>

      <RiskCard token={market.baseToken} />

      <Panel>
        <Text className="font-bold text-neutral-900 dark:text-white">Contract address</Text>
        <Pressable
          accessibilityRole="button"
          onPress={() => {
            void Clipboard.setStringAsync(market.baseToken)
            toast.show({ label: 'Contract address copied', variant: 'success' })
          }}
        >
          <Text selectable className="text-sm text-neutral-700 dark:text-neutral-300">
            {market.baseToken}
          </Text>
          <Text className="pt-1 text-xs text-neutral-500 dark:text-neutral-400">Tap to copy</Text>
        </Pressable>
        <View className="flex-row gap-3">
          <Pressable
            accessibilityRole="link"
            className="min-h-11 flex-1 items-center justify-center rounded-xl border border-neutral-300 dark:border-neutral-700"
            onPress={() => void Linking.openURL(`https://www.geckoterminal.com/solana/pools/${market.pool}`)}
          >
            <Text className="font-semibold text-neutral-900 dark:text-white">Full chart</Text>
          </Pressable>
          <Pressable
            accessibilityRole="link"
            className="min-h-11 flex-1 items-center justify-center rounded-xl border border-neutral-300 dark:border-neutral-700"
            onPress={() => void Linking.openURL(`https://solscan.io/token/${market.baseToken}`)}
          >
            <Text className="font-semibold text-neutral-900 dark:text-white">Solscan</Text>
          </Pressable>
        </View>
      </Panel>

      <Panel>
        <Text className="font-bold text-neutral-900 dark:text-white">Live from CoinGecko</Text>
        <View className="flex-row flex-wrap gap-y-3">
          <Stat label="Liquidity at start" value={usd(market.l0)} />
          <Stat label="Liquidity now" value={usd(market.live?.reserveUsd ?? resolved?.finalReserve)} />
          <Stat
            label="Kept"
            value={pct(retention ?? (resolved?.finalReserve != null ? resolved.finalReserve / market.l0 : null))}
            tone={retention === null ? undefined : retention >= 0.5 ? 'good' : 'bad'}
          />
          <Stat label="Volume 1h" value={usd(market.live?.volumeH1)} />
          <Stat
            label="Buys / sells 15m"
            value={market.live ? `${market.live.buysM15} / ${market.live.sellsM15}` : 'n/a'}
          />
          <Stat
            label="Price 1h"
            value={market.live ? `${market.live.change.h1.toFixed(0)}%` : 'n/a'}
            tone={market.live && market.live.change.h1 < -30 ? 'bad' : undefined}
          />
        </View>
        <Text className="text-xs text-neutral-500 dark:text-neutral-400">
          Rule: the coin survives if its pools keep at least 50% of their starting liquidity at the deadline. CoinGecko
          is read about a minute after the deadline. If it has no reading, everyone is refunded.
        </Text>
      </Panel>

      {resolved ? (
        <Panel>
          <Text className="font-bold text-neutral-900 dark:text-white">Autopsy</Text>
          <Text className="text-base text-neutral-800 dark:text-neutral-200">{resolved.autopsy ?? 'Settled.'}</Text>
          <View className="flex-row gap-3">
            <Pressable
              accessibilityRole="button"
              className="flex-1 items-center rounded-xl bg-green-500 py-3"
              onPress={() =>
                void Share.share({
                  message: `$${market.symbol}: ${resolved.autopsy ?? 'settled'} Settled on Solana devnet by Tailbet. Data by Coingecko API.`,
                })
              }
            >
              <Text className="font-bold text-black">Share autopsy</Text>
            </Pressable>
            <Pressable
              accessibilityRole="link"
              className="flex-1 items-center rounded-xl border border-neutral-300 py-3 dark:border-neutral-700"
              onPress={() => void Linking.openURL(explorerTx(resolved.sig))}
            >
              <Text className="font-semibold text-neutral-900 dark:text-white">View on-chain</Text>
            </Pressable>
          </View>
        </Panel>
      ) : (
        <>
          {account ? <PlayMoneyBanner address={account} /> : <Text className="text-sm text-neutral-500">Your first bet creates a free play wallet on this phone.</Text>}
          <Panel>
            <Text className="font-bold text-neutral-900 dark:text-white">Your bet</Text>
            <View className="flex-row gap-2">
              {STAKES.map((s) => (
                <Pressable
                  key={s}
                  accessibilityRole="button"
                  className="flex-1 items-center rounded-xl border py-2.5"
                  onPress={() => setStake(s)}
                  style={{
                    borderColor: stake === s ? GREEN : '#52525B',
                    backgroundColor: stake === s ? `${GREEN}22` : undefined,
                  }}
                >
                  <Text className="font-semibold text-neutral-900 dark:text-white">{s}</Text>
                </Pressable>
              ))}
            </View>
            <Text className="text-xs text-neutral-500 dark:text-neutral-400">Stake in devnet SOL.</Text>

            {cluster.id !== 'solana:devnet' ? (
              <Text className="text-red-500">Switch to Devnet in Settings to bet.</Text>
            ) : (
              <View className="gap-3">
                <BetButton
                  busy={busy === 'Y'}
                  color={GREEN}
                  disabled={!open || busy !== null}
                  label="Survives"
                  sub={market.bettors > 0 ? `pays ${multiple('Y').toFixed(2)}x if it keeps its liquidity` : 'if it keeps its liquidity'}
                  onPress={() => tryBet('Y')}
                />
                <BetButton
                  busy={busy === 'N'}
                  color={RED}
                  disabled={!open || busy !== null}
                  label="Rugs"
                  sub={market.bettors > 0 ? `pays ${multiple('N').toFixed(2)}x, hedges a bag you hold` : 'hedges a bag you hold'}
                  onPress={() => tryBet('N')}
                />
                {!open ? (
                  <Text className="text-center text-sm text-neutral-500">Betting is closed for this market.</Text>
                ) : null}
              </View>
            )}
          </Panel>
        </>
      )}

      {market.mine.length > 0 ? (
        <Panel>
          <Text className="font-bold text-neutral-900 dark:text-white">Your bets here</Text>
          {market.mine.map((b) => (
            <Pressable key={b.sig} onPress={() => void Linking.openURL(explorerTx(b.sig))}>
              <Text className="text-sm text-neutral-700 dark:text-neutral-300">
                {sol(b.lamports)} on {b.side === 'Y' ? 'survives' : 'rugs'}
                {b.late ? ' (too late, refunded)' : ''}, view on-chain
              </Text>
            </Pressable>
          ))}
          {myPos ? (
            <Text
              className="text-base font-bold"
              style={{ color: myPos.result === 'won' ? GREEN : myPos.result === 'lost' ? RED : '#8E8E93' }}
            >
              {myPos.result === 'pending'
                ? 'Waiting for the result. This updates by itself.'
                : myPos.result === 'won'
                  ? `You won +${((myPos.due - myPos.staked) / 1e9).toFixed(3)} SOL`
                  : myPos.result === 'lost'
                    ? `You lost ${(myPos.staked / 1e9).toFixed(3)} SOL`
                    : 'Refunded'}
            </Text>
          ) : null}
        </Panel>
      ) : null}

      {myPos?.result === 'won' ? (
        <Panel>
          <ShareWin symbol={market.symbol} profit={myPos.due - myPos.staked} autopsy={myPos.autopsy} />
        </Panel>
      ) : null}

      <CoingeckoCredit className="pt-2" />
      <ConfirmSheet
        visible={pendingSide !== null}
        side={pendingSide}
        symbol={market.symbol}
        stake={sol(stakeLamports)}
        payout={pendingSide ? `Pays about ${multiple(pendingSide).toFixed(2)}x if you are right` : ''}
        busy={busy !== null}
        onConfirm={() => pendingSide && void bet(pendingSide)}
        onCancel={() => setPendingSide(null)}
        note={
          limits.dailyLimitSol
            ? `Today: ${sol(limits.stakedTodayLamports + stakeLamports)} of your ${limits.dailyLimitSol} SOL daily limit.`
            : undefined
        }
      />
    </ScrollView>
  )
}

function BetButton({
  busy,
  color,
  disabled,
  label,
  onPress,
  sub,
}: {
  busy: boolean
  color: string
  disabled: boolean
  label: string
  onPress: () => void
  sub: string
}) {
  return (
    <Pressable
      accessibilityRole="button"
      className="rounded-2xl px-4 py-4"
      disabled={disabled}
      onPress={onPress}
      style={{ backgroundColor: color, opacity: disabled ? 0.45 : 1 }}
    >
      {busy ? (
        <ActivityIndicator color="#000" />
      ) : (
        <>
          <Text className="text-xl font-extrabold text-black">{label}</Text>
          <Text className="text-sm font-medium text-black/80">{sub}</Text>
        </>
      )}
    </Pressable>
  )
}
