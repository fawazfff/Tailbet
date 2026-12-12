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

export function pools(bets: BetLike[], seed: number): Pools {
  let yes = seed
  let no = seed
  for (const b of bets) {
    if (b.late) continue
    if (b.side === 'Y') yes += b.lamports
    else no += b.lamports
  }
  const total = yes + no
  return { yes, no, pYes: yes / total, pNo: no / total }
}

/** What each wallet is owed. The house seed sits in both pools and is paid from the treasury. */
export function computePayouts(bets: BetLike[], seed: number, outcome: Outcome): Map<string, number> {
  const owed = new Map<string, bigint>()
  const add = (w: string, v: bigint) => owed.set(w, (owed.get(w) ?? 0n) + v)

  for (const b of bets) {
    if (b.late || outcome === 'V') add(b.wallet, BigInt(b.lamports)) // refund
  }
  if (outcome !== 'V') {
    const live = bets.filter((b) => !b.late)
    const p = pools(live, seed)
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
export function quote(bets: BetLike[], seed: number, side: Side, lamports: number): number {
  const p = pools(bets, seed)
  const mine = side === 'Y' ? p.yes + lamports : p.no + lamports
  return (p.yes + p.no + lamports) / mine
}

export function decideOutcome(l0: number, now: number | null, ratio: number): Side {
  if (now === null) return 'N'
  return now >= l0 * ratio ? 'Y' : 'N'
}
