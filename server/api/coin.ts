// "Share-in": paste or share any Solana token address and get CoinGecko vitals plus the crowd's odds.
import { PublicKey } from '@solana/web3.js'
import { tokenVitals } from '../lib/coingecko.js'
import { loadLedger } from '../lib/ledger.js'
import { pools } from '../lib/math.js'
import { fail, json } from './_util.js'

export async function GET(request: Request) {
  try {
    const address = new URL(request.url).searchParams.get('address')?.trim()
    if (!address) return json({ error: 'address is required' }, 400)
    new PublicKey(address) // validates base58
    const [vitals, ledger] = await Promise.all([tokenVitals(address), loadLedger().catch(() => null)])
    if (!vitals) return json({ error: 'CoinGecko has no data for that token' }, 404)
    const m = ledger?.markets.find((x) => x.baseToken === address && !x.resolution)
    const crowd = m
      ? { marketId: m.id, ...pools(m.bets.map((b) => ({ wallet: b.wallet, side: b.side, lamports: b.lamports, late: b.late })), m.seed) }
      : null
    return json({ vitals, crowd }, 200, 10)
  } catch (e) {
    return fail(e, e instanceof Error && /Invalid public key/.test(e.message) ? 400 : 500)
  }
}
