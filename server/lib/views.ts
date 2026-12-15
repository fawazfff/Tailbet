import { cfg } from './config.js'
import { poolSnapshot, type PoolSnap } from './coingecko.js'
import { computePayouts, pools, quote, type BetLike } from './math.js'
import { isOpen } from './engine.js'
import type { Ledger, Market } from './ledger.js'

const t = () => Math.floor(Date.now() / 1000)
const liveCache = new Map<string, { at: number; snap: PoolSnap | null }>()

async function live(pool: string): Promise<PoolSnap | null> {
  const hit = liveCache.get(pool)
  if (hit && Date.now() - hit.at < 15_000) return hit.snap
  let snap: PoolSnap | null = null
  try {
    snap = await poolSnapshot(pool)
  } catch {
    snap = hit?.snap ?? null
  }
  liveCache.set(pool, { at: Date.now(), snap })
  return snap
}

const toBets = (m: Market): BetLike[] => m.bets.map((b) => ({ wallet: b.wallet, side: b.side, lamports: b.lamports, late: b.late }))

export function autopsy(m: Market): string | null {
  const r = m.resolution
  if (!r) return null
  if (r.outcome === 'V') return 'CoinGecko had no reading for this pool, so every bet was refunded.'
  const fin = r.finalReserve
  if (fin === null) return null
  const pct = m.l0 > 0 ? ((fin - m.l0) / m.l0) * 100 : 0
  const sign = pct >= 0 ? '+' : ''
  const head = r.outcome === 'Y' ? 'Survived.' : 'Rugged.'
  return `${head} Liquidity $${Math.round(m.l0).toLocaleString('en-US')} to $${Math.round(fin).toLocaleString('en-US')} (${sign}${pct.toFixed(0)}%).`
}

/** A readable name even for coins whose symbol was lost: the start of the token address. */
const displaySymbol = (m: Market) => (m.symbol && m.symbol !== '?' ? m.symbol : m.baseToken.slice(0, 5).toUpperCase())

export async function marketView(m: Market, wallet?: string) {
  const open = isOpen(m)
  const status = m.resolution ? 'resolved' : open ? 'open' : 'closed'
  const p = pools(toBets(m), m.seed, m.prior)
  const snap = m.resolution ? null : await live(m.pool)
  const mine = wallet ? m.bets.filter((b) => b.wallet === wallet) : []
  return {
    id: m.id,
    pool: m.pool,
    baseToken: m.baseToken,
    symbol: displaySymbol(m),
    image: snap?.image ?? null,
    question: `Will ${displaySymbol(m)} keep at least ${Math.round(cfg.survivalRatio * 100)}% of its liquidity?`,
    createdAt: m.createdAt,
    deadline: m.deadline,
    closesAt: m.deadline - cfg.closeBufferSec,
    status,
    l0: m.l0,
    seed: m.seed,
    prior: m.prior,
    pools: p,
    bettors: new Set(m.bets.filter((b) => !b.late).map((b) => b.wallet)).size,
    quoteYes: quote(toBets(m), m.seed, 'Y', cfg.minBetLamports * 5, m.prior),
    quoteNo: quote(toBets(m), m.seed, 'N', cfg.minBetLamports * 5, m.prior),
    live: snap
      ? {
          reserveUsd: snap.reserveUsd,
          priceUsd: snap.priceUsd,
          retention: snap.reserveUsd !== null && m.l0 > 0 ? snap.reserveUsd / m.l0 : null,
          volumeH1: snap.volumeH1,
          buysM15: snap.buysM15,
          sellsM15: snap.sellsM15,
          // brand-new pools sometimes report nonsense like +4,000,000%: keep it readable
          change: { m5: clampPct(snap.change.m5), h1: clampPct(snap.change.h1) },
        }
      : null,
    resolution: m.resolution
      ? { outcome: m.resolution.outcome, finalReserve: m.resolution.finalReserve, at: m.resolution.time, sig: m.resolution.sig, autopsy: autopsy(m) }
      : null,
    mine: mine.map((b) => ({ sig: b.sig, side: b.side, lamports: b.lamports, late: b.late })),
    createSig: m.createSig,
  }
}

export function positions(markets: Market[], wallet: string) {
  const out: any[] = []
  for (const m of markets) {
    const mine = m.bets.filter((b) => b.wallet === wallet)
    if (!mine.length) continue
    const due = m.resolution ? computePayouts(toBets(m), m.seed, m.resolution.outcome, m.prior).get(wallet) ?? 0 : 0
    const staked = mine.reduce((s, b) => s + b.lamports, 0)
    let result: 'pending' | 'won' | 'lost' | 'refunded' = 'pending'
    if (m.resolution) result = m.resolution.outcome === 'V' ? 'refunded' : due > staked ? 'won' : due >= staked && due > 0 ? 'refunded' : 'lost'
    out.push({
      marketId: m.id,
      symbol: displaySymbol(m),
      deadline: m.deadline,
      bets: mine.map((b) => ({ sig: b.sig, side: b.side, lamports: b.lamports, late: b.late })),
      staked,
      due,
      paid: m.paid[wallet] ?? 0,
      result,
      outcome: m.resolution?.outcome ?? null,
      autopsy: autopsy(m),
    })
  }
  return out.sort((a, b) => b.deadline - a.deadline)
}

/** Top players by play-money profit on settled markets. Refunds count as zero. */
export function leaderboard(markets: Market[], limit = 20, since = 0) {
  const by = new Map<string, { wallet: string; net: number; wins: number; losses: number }>()
  for (const m of markets) {
    if (!m.resolution || m.resolution.time < since) continue
    const due = computePayouts(toBets(m), m.seed, m.resolution.outcome, m.prior)
    const staked = new Map<string, number>()
    for (const b of m.bets) if (!b.late) staked.set(b.wallet, (staked.get(b.wallet) ?? 0) + b.lamports)
    for (const [wallet, s] of staked) {
      const d = due.get(wallet) ?? 0
      const row = by.get(wallet) ?? { wallet, net: 0, wins: 0, losses: 0 }
      if (m.resolution.outcome !== 'V') {
        row.net += d - s
        if (d > s) row.wins++
        else if (d < s) row.losses++
      }
      by.set(wallet, row)
    }
  }
  return [...by.values()].sort((a, b) => b.net - a.net).slice(0, limit)
}

const clampPct = (v: number) => Math.max(-100, Math.min(9999, v))

/**
 * Two server instances can open a market on the same coin in the same second. Hide the
 * twin that nobody bet on, so the list never shows a coin twice. A twin with bets stays.
 */
export function hideEmptyTwins<T extends { id: string; baseToken: string; deadline: number; bets: unknown[]; resolution: unknown }>(ms: T[]): T[] {
  const keep: T[] = []
  for (const m of ms) {
    const twin = keep.find((k) => k.baseToken === m.baseToken && Math.abs(k.deadline - m.deadline) < 120)
    if (!twin) { keep.push(m); continue }
    if (m.bets.length === 0) continue
    if (twin.bets.length === 0) keep[keep.indexOf(twin)] = m
    else keep.push(m)
  }
  return keep
}

/** Start of the current leaderboard season: Monday 00:00 UTC. */
export function seasonStart(nowSec = t()): number {
  const d = new Date(nowSec * 1000)
  const daysSinceMonday = (d.getUTCDay() + 6) % 7
  return Math.floor(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() - daysSinceMonday) / 1000)
}

/**
 * Rug radar: how new coins did over the last `hours`, and how often the odds called it.
 * The odds' call is the side above 50% at the deadline: the crowd's bets on top of the
 * CoinGecko-based opening odds. Refunded markets are left out.
 */
export function radar(ledger: Pick<Ledger, 'markets' | 'settled'>, hours = 24, nowSec = t()) {
  const from = nowSec - hours * 3600
  const withBets = new Map(ledger.markets.filter((m) => m.bets.length).map((m) => [m.id, m]))
  let settled = 0
  let rugged = 0
  let right = 0
  for (const s of ledger.settled) {
    if (s.deadline < from || s.outcome === 'V') continue
    const m = withBets.get(s.id)
    const pYes = m ? pools(toBets(m), m.seed, m.prior).pYes : s.prior
    const call = pYes >= 0.5 ? 'Y' : 'N'
    settled++
    if (s.outcome === 'N') rugged++
    if (call === s.outcome) right++
  }
  return {
    hours,
    settled,
    ruggedPct: settled ? Math.round((rugged / settled) * 100) : null,
    oddsRightPct: settled ? Math.round((right / settled) * 100) : null,
  }
}
