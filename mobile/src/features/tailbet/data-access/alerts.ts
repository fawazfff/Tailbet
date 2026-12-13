import * as Notifications from 'expo-notifications'
import { useEffect } from 'react'

import { alreadyAlerted, useWatchlist } from '@/features/tailbet/data-access/watchlist'
import { useMarkets, usePositions } from '@/features/tailbet/data-access/queries'
import { ensureNotificationPermission } from '@/features/tailbet/data-access/notify'

async function ping(title: string, body: string) {
  if (!(await ensureNotificationPermission())) return
  await Notifications.scheduleNotificationAsync({ content: { title, body, sound: true }, trigger: null })
}

/**
 * Local alerts while the app is running: your result with the amount, and a warning when a coin you
 * starred is losing its liquidity fast. No push server needed.
 */
export function useAlerts(address?: string) {
  const { data: pos } = usePositions(address)
  const { data: mk } = useMarkets(address)
  const watch = useWatchlist()

  useEffect(() => {
    for (const p of pos?.positions ?? []) {
      if (p.result === 'pending') continue
      if (alreadyAlerted(`res:${p.marketId}:${p.result}`)) continue
      const sol = (n: number) => (n / 1e9).toFixed(3)
      if (p.result === 'won') void ping(`You won on $${p.symbol}`, `+${sol(p.due - p.staked)} SOL. It is on its way to your wallet.`)
      else if (p.result === 'lost') void ping(`$${p.symbol} settled`, `You lost ${sol(p.staked)} SOL. ${p.autopsy ?? ''}`)
      else void ping(`$${p.symbol} refunded`, `Your ${sol(p.staked)} SOL stake came back.`)
    }
  }, [pos])

  useEffect(() => {
    for (const m of mk?.markets ?? []) {
      if (m.status !== 'open' || !watch.includes(m.baseToken)) continue
      const r = m.live?.retention
      if (r != null && r < 0.7 && !alreadyAlerted(`drop:${m.id}`)) {
        void ping(`$${m.symbol} is dumping`, `Liquidity is down to ${(r * 100).toFixed(0)}% of its start. Open Tailbet.`)
      }
    }
  }, [mk, watch])
}
