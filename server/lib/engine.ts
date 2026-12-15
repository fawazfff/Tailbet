import { PublicKey } from '@solana/web3.js'
import { cfg } from './config.js'
import { freshPools, poolSnapshot, tokenVitals, type PoolSnap } from './coingecko.js'
import { computePayouts, decideOutcome, pools, survivalPrior, type BetLike } from './math.js'
import { encodeFaucet, encodeMarket, encodePayout, marketId, safeSymbol } from './memo.js'
import { escrow, connection, sendFromEscrow } from './solana.js'
import { invalidateLedger, loadLedger, type Market } from './ledger.js'
import { hideEmptyTwins } from './views.js'

const now = () => Math.floor(Date.now() / 1000)
let busy: Promise<unknown> | null = null

export const isOpen = (m: Market, t = now()) => !m.resolution && t < m.deadline - cfg.closeBufferSec
export const isDue = (m: Market, t = now()) => !m.resolution && t >= m.deadline + cfg.settleDelaySec

/** Open new flash markets on the freshest pools, up to the cap. */
export async function createMarkets(): Promise<string[]> {
  const ledger = await loadLedger(0)
  const t = now()
  const open = hideEmptyTwins(ledger.markets).filter((m) => isOpen(m, t))
  const need = cfg.maxOpenMarkets - open.length
  if (need <= 0) return []
  const taken = new Set(ledger.markets.filter((m) => !m.resolution || t - m.deadline < 3600).map((m) => m.baseToken))
  const candidates = (await freshPools(cfg.minLiquidityUsd)).filter(
    (p: PoolSnap) => p.reserveUsd !== null && p.reserveUsd >= cfg.minLiquidityUsd && p.baseToken && !taken.has(p.baseToken),
  )
  const created: string[] = []
  const seen = new Set<string>()
  // copycat coins reuse popular names: never list two open markets with the same name
  const names = new Set(open.map((m) => m.symbol.toLowerCase()))
  for (const p of candidates) {
    if (created.length >= need) break
    if (seen.has(p.baseToken) || names.has(safeSymbol(p.symbol).toLowerCase())) continue
    seen.add(p.baseToken)
    names.add(safeSymbol(p.symbol).toLowerCase())
    // another server instance may have opened this coin a moment ago
    invalidateLedger()
    if ((await loadLedger(0)).markets.some((m) => m.baseToken === p.baseToken && !m.resolution)) continue
    const minutes = cfg.durations[created.length % cfg.durations.length]
    const deadline = t + minutes * 60
    let prior = 0.5
    try {
      prior = survivalPrior(await tokenVitals(p.baseToken))
    } catch {
      /* CoinGecko hiccup: open at even odds */
    }
    const memo = encodeMarket({
      pool: p.address,
      baseToken: p.baseToken,
      symbol: p.symbol,
      l0: p.reserveUsd!,
      createdAt: t,
      deadline,
      seed: cfg.seedLamports,
      prior,
    })
    await sendFromEscrow(memo)
    created.push(marketId(p.address, deadline))
  }
  if (created.length) invalidateLedger()
  return created
}

/** Settle every market whose deadline has passed and pay the winners from the escrow wallet. */
export async function resolveDue(): Promise<{ id: string; outcome: string; paid: number }[]> {
  const ledger = await loadLedger(0)
  const t = now()
  const results: { id: string; outcome: string; paid: number }[] = []
  for (const listed of ledger.markets.filter((x) => isDue(x, t) || (x.resolution && owedLeft(x).length > 0))) {
    // Another server instance may have settled this market a moment ago: look again right before paying.
    const m = (await loadLedger(0)).markets.find((x) => x.id === listed.id)
    if (!m || !(isDue(m, t) || (m.resolution && owedLeft(m).length > 0))) continue
    let outcome = m.resolution?.outcome
    let finalReserve = m.resolution?.finalReserve ?? null
    if (!outcome) {
      let snap: PoolSnap | null = null
      try {
        snap = await poolSnapshot(m.pool)
      } catch {
        snap = null
      }
      finalReserve = snap?.reserveUsd ?? null
      if (finalReserve === null) {
        // no reading: wait for CoinGecko, and void (refund) if it never comes
        if (t < m.deadline + cfg.voidAfterSec) continue
        outcome = 'V'
      } else {
        outcome = decideOutcome(m.l0, finalReserve, cfg.survivalRatio)
      }
    }
    const bets: BetLike[] = m.bets.map((b) => ({ wallet: b.wallet, side: b.side, lamports: b.lamports, late: b.late }))
    const due = computePayouts(bets, m.seed, outcome, m.prior)
    const todo = [...due].map(([to, lamports]) => ({ to, lamports: lamports - (m.paid[to] ?? 0) })).filter((x) => x.lamports > 0)
    const memo = encodePayout(m.id, outcome, finalReserve)
    if (todo.length === 0 && !m.resolution) {
      await sendFromEscrow(memo) // nobody to pay, but record the result on-chain
    }
    for (let i = 0; i < todo.length; i += 10) {
      await sendFromEscrow(memo, todo.slice(i, i + 10))
    }
    results.push({ id: m.id, outcome, paid: todo.reduce((s, x) => s + x.lamports, 0) })
    invalidateLedger()
  }
  return results
}

function owedLeft(m: Market) {
  if (!m.resolution) return []
  const bets: BetLike[] = m.bets.map((b) => ({ wallet: b.wallet, side: b.side, lamports: b.lamports, late: b.late }))
  return [...computePayouts(bets, m.seed, m.resolution.outcome, m.prior)].filter(([w, v]) => v - (m.paid[w] ?? 0) > 0)
}

/** One serialized pass: resolve, then open. Safe to call from many requests at once. */
export function syncAll() {
  return (busy ??= (async () => {
    try {
      const resolved = await resolveDue()
      const created = await createMarkets()
      return { resolved, created }
    } finally {
      busy = null
    }
  })()) as Promise<{ resolved: Awaited<ReturnType<typeof resolveDue>>; created: string[] }>
}

/** Free devnet play money for a new wallet. Limited per wallet per day. */
export async function faucet(wallet: string) {
  const to = new PublicKey(wallet).toBase58() // throws on garbage
  const c = connection()
  const bal = await c.getBalance(new PublicKey(to), 'confirmed')
  if (bal >= cfg.faucetBelowLamports) return { sent: 0, reason: `You already have enough play SOL (${(bal / 1e9).toFixed(2)}). Go place a bet.` }
  const ledger = await loadLedger(0)
  const recent = ledger.faucet.filter((f) => f.wallet === to && now() - f.time < 86400).length
  if (recent >= cfg.faucetPerDay) return { sent: 0, reason: 'Daily play-SOL limit reached.' }
  const treasury = await c.getBalance(escrow().publicKey, 'confirmed')
  // keep at least 1 SOL in escrow so winners can always be paid
  if (treasury < cfg.faucetLamports + 1_000_000_000) return { sent: 0, reason: 'The house is low on play SOL. Tap Get free SOL to use the public devnet faucet.' }
  const sig = await sendFromEscrow(encodeFaucet(), [{ to, lamports: cfg.faucetLamports }])
  invalidateLedger()
  return { sent: cfg.faucetLamports, sig }
}

export { pools }
