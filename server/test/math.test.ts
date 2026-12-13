import { describe, expect, it } from 'vitest'
import { computePayouts, decideOutcome, pools, quote, seedSplit, survivalPrior } from '../lib/math.js'

const SEED = 50_000_000
const bet = (wallet: string, side: 'Y' | 'N', lamports: number, late = false) => ({ wallet, side, lamports, late })

describe('pari-mutuel maths', () => {
  it('splits the losing pool among winners pro rata', () => {
    const bets = [bet('ada', 'N', 1_000_000_000), bet('ben', 'Y', 1_000_000_000), bet('chidi', 'Y', 2_000_000_000)]
    const p = computePayouts(bets, 0, 'Y')
    expect(p.get('ben')).toBe(1_333_333_333)
    expect(p.get('chidi')).toBe(2_666_666_666)
    expect(p.has('ada')).toBe(false)
  })

  it('never pays out more than stakes plus the house seed', () => {
    const bets = [bet('a', 'Y', 300_000_000), bet('b', 'N', 120_000_000), bet('c', 'Y', 70_000_000), bet('d', 'N', 10_000_000)]
    for (const o of ['Y', 'N'] as const) {
      const total = [...computePayouts(bets, SEED, o).values()].reduce((s, v) => s + v, 0)
      const stakes = bets.reduce((s, b) => s + b.lamports, 0)
      expect(total).toBeLessThanOrEqual(stakes + 2 * SEED)
    }
  })

  it('bets against the house pay out even with no other bettors', () => {
    const p = computePayouts([bet('a', 'N', 100_000_000)], SEED, 'N')
    expect(p.get('a')).toBeGreaterThan(100_000_000)
    expect(p.get('a')).toBeLessThanOrEqual(100_000_000 + 2 * SEED)
  })

  it('refunds everyone when the market is void', () => {
    const p = computePayouts([bet('a', 'Y', 10_000_000), bet('b', 'N', 20_000_000)], SEED, 'V')
    expect(p.get('a')).toBe(10_000_000)
    expect(p.get('b')).toBe(20_000_000)
  })

  it('refunds late bets and ignores them in the pool', () => {
    const bets = [bet('a', 'Y', 100_000_000), bet('late', 'N', 500_000_000, true)]
    expect(pools(bets, SEED).no).toBe(SEED)
    const p = computePayouts(bets, SEED, 'Y')
    expect(p.get('late')).toBe(500_000_000)
  })

  it('handles stakes large enough to overflow a double', () => {
    const big = 9_000_000_000_000_000
    const p = computePayouts([bet('a', 'Y', big), bet('b', 'N', big)], 0, 'Y')
    expect(p.get('a')).toBe(big * 2)
  })

  it('quotes a sensible multiplier', () => {
    expect(quote([], SEED, 'Y', 50_000_000)).toBeCloseTo(1.5, 5)
  })

  it('decides survival by liquidity retention', () => {
    expect(decideOutcome(10_000, 6_000, 0.5)).toBe('Y')
    expect(decideOutcome(10_000, 4_999, 0.5)).toBe('N')
    expect(decideOutcome(10_000, 0, 0.5)).toBe('N')
  })
})

describe('opening odds from CoinGecko data', () => {
  it('splits the house seed by the prior and keeps the total', () => {
    const s = seedSplit(50_000_000, 0.3)
    expect(s.yes + s.no).toBe(100_000_000)
    expect(s.yes).toBe(30_000_000)
  })
  it('makes risky coins pay more on survives and safe coins pay more on rugs', () => {
    const risky = survivalPrior({ gtScore: 20, holders: 30, top10Pct: 90, mintAuthority: 'x', freezeAuthority: 'y' })
    const solid = survivalPrior({ gtScore: 80, holders: 5000, top10Pct: 25, mintAuthority: null, freezeAuthority: null })
    expect(risky).toBeLessThan(0.3)
    expect(solid).toBeGreaterThan(0.6)
    expect(quote([], 50_000_000, 'Y', 50_000_000, risky)).toBeGreaterThan(quote([], 50_000_000, 'Y', 50_000_000, solid))
  })
  it('pays total pool to the winning side whatever the prior', () => {
    const bets = [bet('a', 'Y', 200_000_000)]
    const owed = computePayouts(bets, SEED, 'Y', 0.2).get('a') ?? 0
    expect(owed).toBeLessThanOrEqual(200_000_000 + 2 * SEED)
  })
})
