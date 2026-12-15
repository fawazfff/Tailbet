// Compact on-chain memo format. Every market, bet and payout is a public devnet transaction.
//   market  tb1|m|<pool>|<baseToken>|<symbol>|<l0Usd>|<createdUnix>|<deadlineUnix>|<seedLamports>|<priorBps>
//   bet     tb1|b|<marketId>|<Y|N>
//   payout  tb1|p|<marketId>|<Y|N|V>|<finalReserveUsd>
//   faucet  tb1|f
import type { Outcome, Side } from './math.js'

export interface MarketSpec {
  id: string
  pool: string
  baseToken: string
  symbol: string
  l0: number
  createdAt: number
  deadline: number
  seed: number
  /** Opening probability of "survives", 0.1..0.9. */
  prior: number
}

export const marketId = (pool: string, deadline: number) => `${pool.slice(0, 8)}${deadline.toString(36)}`

export function safeSymbol(s: string): string {
  // keep letters and digits from any alphabet (many new coins have Chinese or other non-Latin names)
  return Array.from((s || '?').replace(/[^\p{L}\p{N}$._-]/gu, '')).slice(0, 12).join('') || '?'
}

export const encodeMarket = (m: Omit<MarketSpec, 'id'>) =>
  ['tb1', 'm', m.pool, m.baseToken, safeSymbol(m.symbol), Math.round(m.l0), m.createdAt, m.deadline, m.seed, Math.round(m.prior * 10000)].join('|')

export const encodeBet = (id: string, side: Side) => `tb1|b|${id}|${side}`
export const encodePayout = (id: string, outcome: Outcome, finalReserve: number | null) =>
  `tb1|p|${id}|${outcome}|${finalReserve === null ? '' : Math.round(finalReserve)}`
export const encodeFaucet = () => 'tb1|f'

export type Parsed =
  | { kind: 'market'; spec: MarketSpec }
  | { kind: 'bet'; marketId: string; side: Side }
  | { kind: 'payout'; marketId: string; outcome: Outcome; finalReserve: number | null }
  | { kind: 'faucet' }

export function parseMemo(text: string): Parsed | null {
  const s = text.replace(/^\[\d+\]\s*/, '') // RPC prefixes memos with "[len] "
  const p = s.split('|')
  if (p[0] !== 'tb1') return null
  if (p[1] === 'm' && (p.length === 9 || p.length === 10)) {
    const [, , pool, baseToken, symbol, l0, createdAt, deadline, seed, priorBps] = p
    const spec: MarketSpec = {
      id: marketId(pool, Number(deadline)),
      pool,
      baseToken,
      symbol,
      l0: Number(l0),
      createdAt: Number(createdAt),
      deadline: Number(deadline),
      seed: Number(seed),
      prior: priorBps === undefined ? 0.5 : Number(priorBps) / 10000,
    }
    if (!(spec.prior >= 0.1 && spec.prior <= 0.9)) return null
    if ([spec.l0, spec.createdAt, spec.deadline, spec.seed].some((n) => !Number.isFinite(n))) return null
    return { kind: 'market', spec }
  }
  if (p[1] === 'b' && p.length === 4 && (p[3] === 'Y' || p[3] === 'N')) {
    return { kind: 'bet', marketId: p[2], side: p[3] }
  }
  if (p[1] === 'p' && p.length >= 4 && ['Y', 'N', 'V'].includes(p[3])) {
    const fr = p[4] === undefined || p[4] === '' ? null : Number(p[4])
    return { kind: 'payout', marketId: p[2], outcome: p[3] as Outcome, finalReserve: fr }
  }
  if (p[1] === 'f') return { kind: 'faucet' }
  return null
}
