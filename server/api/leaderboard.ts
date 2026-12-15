import { loadLedger } from '../lib/ledger.js'
import { leaderboard, seasonStart } from '../lib/views.js'
import { fail, json, nudgeSync } from './_util.js'

// ?period=week gives this week's season (resets Monday 00:00 UTC); anything else is all-time.
export async function GET(request: Request) {
  try {
    nudgeSync()
    const ledger = await loadLedger()
    const week = new URL(request.url).searchParams.get('period') === 'week'
    const start = week ? seasonStart() : 0
    return json({
      leaders: leaderboard(ledger.markets, 20, start),
      season: week ? { start, end: start + 7 * 86400 } : null,
    })
  } catch (e) {
    return fail(e)
  }
}
