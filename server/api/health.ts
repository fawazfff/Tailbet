import { connection, escrow } from '../lib/solana.js'
import { fail, json } from './_util.js'

export async function GET() {
  try {
    const e = escrow().publicKey
    const lamports = await connection().getBalance(e, 'confirmed')
    return json({ ok: true, cluster: 'devnet', escrow: e.toBase58(), balanceSol: lamports / 1e9 })
  } catch (err) {
    return fail(err)
  }
}
