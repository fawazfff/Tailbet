// Pure pari-mutuel maths. Uses BigInt: lamports * lamports overflows a double.
export type Side = 'Y' | 'N' // Y = survives, N = rugs
export type Outcome = Side | 'V' // V = void, everyone refunded

export interface BetLike {
  wallet: string
  side: Side
  lamports: number
  /** Bets placed after betting closed are refunded, never counted. */
  late?: boolean
}

export interface Pools {
  yes: number
  no: number
  /** Share of the pool backing "survives", 0..1. */
  pYes: number
  pNo: number
}

/** Split the house seed (2 x `seed` in total) between the sides by the opening survival probability. */
export function seedSplit(seed: number, prior = 0.5): { yes: number; no: number } {
  const p = Math.min(0.9, Math.max(0.1, prior))
  const yes = Math.round(2 * seed * p)
  return { yes, no: 2 * seed - yes }
}

export interface VitalsLike {
  gtScore: number | null
  holders: number | null
  top10Pct: number | null
  mintAuthority: string | null
  freezeAuthority: string | null
}

/**
 * Opening odds that a brand-new coin keeps its liquidity, from CoinGecko's token data.
 * New coins rug more often than not, so the base is below one half. Evidence moves it, within 0.2..0.8.
 */
export function survivalPrior(v: VitalsLike | null): number {
  if (!v) return 0.5
  let p = 0.45
  if (v.gtScore !== null) p += (v.gtScore - 50) * 0.004
  if (v.top10Pct !== null) p += v.top10Pct > 80 ? -0.12 : v.top10Pct > 60 ? -0.06 : v.top10Pct < 40 ? 0.05 : 0
  if (v.holders !== null) p += v.holders < 50 ? -0.08 : v.holders > 1000 ? 0.06 : 0
  if (v.mintAuthority) p -= 0.08
  if (v.freezeAuthority) p -= 0.05
  return Math.round(Math.min(0.8, Math.max(0.2, p)) * 100) / 100
}

export function pools(bets: BetLike[], seed: number, prior = 0.5): Pools {
  const sp = seedSplit(seed, prior)
  let yes = sp.yes
  let no = sp.no
  for (const b of bets) {
    if (b.late) continue
    if (b.side === 'Y') yes += b.lamports
    else no += b.lamports
  }
  const total = yes + no
  return { yes, no, pYes: yes / total, pNo: no / total }
}

/** What each wallet is owed. The house seed sits in both pools and is paid from the treasury. */
export function computePayouts(bets: BetLike[], seed: number, outcome: Outcome, prior = 0.5): Map<string, number> {
  const owed = new Map<string, bigint>()
  const add = (w: string, v: bigint) => owed.set(w, (owed.get(w) ?? 0n) + v)

  for (const b of bets) {
    if (b.late || outcome === 'V') add(b.wallet, BigInt(b.lamports)) // refund
  }
  if (outcome !== 'V') {
    const live = bets.filter((b) => !b.late)
    const p = pools(live, seed, prior)
    const total = BigInt(p.yes) + BigInt(p.no)
    const winPool = BigInt(outcome === 'Y' ? p.yes : p.no)
    for (const b of live) {
      if (b.side !== outcome) continue
      add(b.wallet, (BigInt(b.lamports) * total) / winPool)
    }
  }
  const out = new Map<string, number>()
  for (const [w, v] of owed) out.set(w, Number(v))
  return out
}

/** Multiplier a bet of `lamports` on `side` would pay right now if it wins. */
export function quote(bets: BetLike[], seed: number, side: Side, lamports: number, prior = 0.5): number {
  const p = pools(bets, seed, prior)
  const mine = side === 'Y' ? p.yes + lamports : p.no + lamports
  return (p.yes + p.no + lamports) / mine
}

export function decideOutcome(l0: number, now: number | null, ratio: number): Side {
  if (now === null) return 'N'
  return now >= l0 * ratio ? 'Y' : 'N'
}
