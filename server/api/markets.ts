import { loadLedger } from '../lib/ledger.js'
import { hideEmptyTwins, marketView, radar } from '../lib/views.js'
import { cfg } from '../lib/config.js'
import { escrow } from '../lib/solana.js'
import { fail, json, nudgeSync } from './_util.js'

export async function GET(request: Request) {
  try {
    const url = new URL(request.url)
    const wallet = url.searchParams.get('wallet') ?? undefined
    nudgeSync()
    const ledger = await loadLedger()
    const recent = hideEmptyTwins(ledger.markets).filter((m) => !m.resolution || Date.now() / 1000 - m.resolution.time < 6 * 3600).slice(0, 30)
    const markets = await Promise.all(recent.map((m) => marketView(m, wallet)))
    return json({
      now: Math.floor(Date.now() / 1000),
      escrow: escrow().publicKey.toBase58(),
      limits: { min: cfg.minBetLamports, max: cfg.maxBetLamports, closeBufferSec: cfg.closeBufferSec },
      markets,
      radar: radar(ledger),
    })
  } catch (e) {
    return fail(e)
  }
}
