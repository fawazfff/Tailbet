import { faucet } from '../lib/engine.js'
import { fail, json } from './_util.js'

export async function POST(request: Request) {
  try {
    const { wallet } = (await request.json()) as { wallet?: string }
    if (!wallet) return json({ error: 'wallet is required' }, 400)
    return json(await faucet(wallet))
  } catch (e) {
    return fail(e, 400)
  }
}
