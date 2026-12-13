import { poolChart } from '../lib/coingecko.js'
import { fail, json } from './_util.js'

export async function GET(request: Request) {
  try {
    const pool = new URL(request.url).searchParams.get('pool')?.trim()
    if (!pool || !/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(pool)) return json({ error: 'pool is required' }, 400)
    return json({ points: await poolChart(pool) }, 200, 15)
  } catch (e) {
    return fail(e)
  }
}
