import { waitUntil } from '@vercel/functions'
import { syncAll } from '../lib/engine.js'

export const json = (data: unknown, status = 200, maxAge = 0) =>
  new Response(JSON.stringify(data), {
    status,
    headers: {
      'content-type': 'application/json',
      'access-control-allow-origin': '*',
      'cache-control': maxAge ? `public, s-maxage=${maxAge}, stale-while-revalidate=${maxAge * 2}` : 'no-store',
    },
  })

export const fail = (e: unknown, status = 500) =>
  json({ error: e instanceof Error ? e.message : String(e) }, status)

let lastSync = 0
/** Serverless has no timer, so any request can nudge the market engine. Throttled to once per 20 s. */
export function nudgeSync() {
  if (Date.now() - lastSync < 20_000) return
  lastSync = Date.now()
  const p = syncAll().catch((e) => console.error('sync failed', e))
  try {
    waitUntil(p)
  } catch {
    /* not on Vercel */
  }
}
