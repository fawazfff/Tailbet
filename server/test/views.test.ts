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
