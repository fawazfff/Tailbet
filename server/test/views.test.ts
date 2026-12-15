import { describe, expect, it } from 'vitest'
import { hideEmptyTwins } from '../lib/views.js'

const m = (id: string, baseToken: string, deadline: number, bets = 0) => ({ id, baseToken, deadline, bets: Array(bets).fill({}), resolution: null })

describe('hideEmptyTwins', () => {
  it('drops a twin nobody bet on', () => {
    expect(hideEmptyTwins([m('a', 'X', 1000), m('b', 'X', 1001)]).map((x) => x.id)).toEqual(['a'])
  })
  it('keeps the twin that has bets', () => {
    expect(hideEmptyTwins([m('a', 'X', 1000), m('b', 'X', 1001, 1)]).map((x) => x.id)).toEqual(['b'])
    expect(hideEmptyTwins([m('a', 'X', 1000, 2), m('b', 'X', 1001, 1)]).map((x) => x.id)).toEqual(['a', 'b'])
  })
  it('keeps later markets on the same coin', () => {
    expect(hideEmptyTwins([m('a', 'X', 1000), m('b', 'X', 5000), m('c', 'Y', 1000)]).length).toBe(3)
  })
})

import { radar, seasonStart } from '../lib/views.js'
describe('seasonStart', () => {
  it('is the Monday 00:00 UTC of the current week', () => {
    // Tue 15 Dec 2026 06:00 UTC -> Mon 14 Dec 2026 00:00 UTC
    expect(seasonStart(Date.UTC(2026, 11, 15, 6) / 1000)).toBe(Date.UTC(2026, 11, 14) / 1000)
    // a Monday stays itself; a Sunday goes back six days
    expect(seasonStart(Date.UTC(2026, 11, 14, 23) / 1000)).toBe(Date.UTC(2026, 11, 14) / 1000)
    expect(seasonStart(Date.UTC(2026, 11, 20, 12) / 1000)).toBe(Date.UTC(2026, 11, 14) / 1000)
  })
})
describe('radar', () => {
  it('counts rugs and how often the odds called it, skipping refunds and old markets', () => {
    const now = 100_000
    const settled = [
      { id: 'a', prior: 0.3, deadline: now - 60, outcome: 'N' as const }, // call N, right, rugged
      { id: 'b', prior: 0.3, deadline: now - 60, outcome: 'Y' as const }, // call N, wrong
      { id: 'c', prior: 0.7, deadline: now - 60, outcome: 'Y' as const }, // call Y, right
      { id: 'd', prior: 0.3, deadline: now - 60, outcome: 'V' as const }, // refunded: skipped
      { id: 'e', prior: 0.3, deadline: now - 90_000, outcome: 'N' as const }, // too old
    ]
    expect(radar({ markets: [], settled }, 24, now)).toEqual({ hours: 24, settled: 3, ruggedPct: 33, oddsRightPct: 67 })
    expect(radar({ markets: [], settled: [] }, 24, now).oddsRightPct).toBeNull()
  })
})
