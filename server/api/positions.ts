import { loadLedger } from '../lib/ledger'
import { positions } from '../lib/views'
import { fail, json, nudgeSync } from './_util'

export async function GET(request: Request) {
  try {
    const wallet = new URL(request.url).searchParams.get('wallet')
    if (!wallet) return json({ error: 'wallet is required' }, 400)
    nudgeSync()
    const ledger = await loadLedger()
    return json({ positions: positions(ledger.markets, wallet) })
  } catch (e) {
    return fail(e)
  }
}
