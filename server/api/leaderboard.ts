import { loadLedger } from '../lib/ledger.js'
import { leaderboard } from '../lib/views.js'
import { fail, json, nudgeSync } from './_util.js'

export async function GET() {
  try {
    nudgeSync()
    const ledger = await loadLedger()
    return json({ leaders: leaderboard(ledger.markets) })
  } catch (e) {
    return fail(e)
  }
}
