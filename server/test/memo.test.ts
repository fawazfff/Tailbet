import { describe, expect, it } from 'vitest'
import { encodeBet, encodeMarket, encodePayout, parseMemo, marketId, safeSymbol } from '../lib/memo.js'

describe('memo format', () => {
  it('round-trips a market', () => {
    const memo = encodeMarket({ pool: 'Pool1111111111111111111111111111111111111', baseToken: 'Tok', symbol: 'BO|NK', l0: 5123.7, createdAt: 100, deadline: 1000, seed: 5, prior: 0.62 })
    const p = parseMemo(memo)
    expect(p?.kind).toBe('market')
    if (p?.kind === 'market') {
      expect(p.spec.symbol).toBe('BONK')
      expect(p.spec.id).toBe(marketId('Pool1111111111111111111111111111111111111', 1000))
      expect(p.spec.l0).toBe(5124)
      expect(p.spec.prior).toBeCloseTo(0.62)
    }
  })
  it('round-trips bets and payouts, tolerating the RPC length prefix', () => {
    expect(parseMemo('[14] ' + encodeBet('abc', 'N'))).toEqual({ kind: 'bet', marketId: 'abc', side: 'N' })
    expect(parseMemo(encodePayout('abc', 'Y', 2500.4))).toEqual({ kind: 'payout', marketId: 'abc', outcome: 'Y', finalReserve: 2500 })
    expect(parseMemo(encodePayout('abc', 'V', null))).toEqual({ kind: 'payout', marketId: 'abc', outcome: 'V', finalReserve: null })
  })
  it('rejects junk', () => {
    expect(parseMemo('hello')).toBeNull()
    expect(parseMemo('tb1|b|x|Z')).toBeNull()
    expect(parseMemo('tb1|m|too|few')).toBeNull()
  })
  it('cleans symbols', () => {
    expect(safeSymbol('a|b c')).toBe('abc')
    expect(safeSymbol('')).toBe('?')
  })
  it('reads old markets without a prior as even odds', () => {
    const p = parseMemo('tb1|m|PoolAddr|Tok|BONK|5000|100|1000|50000000')
    expect(p?.kind === 'market' && p.spec.prior).toBe(0.5)
  })
})

describe('safeSymbol', () => {
  it('keeps non-Latin names and drops separators', () => {
    expect(safeSymbol('狗狗币')).toBe('狗狗币')
    expect(safeSymbol('A|B C')).toBe('ABC')
    expect(safeSymbol('')).toBe('?')
  })
})
