// Backup heartbeat: a GitHub Actions timer pings this every few minutes.
import { cfg } from '../lib/config.js'
import { syncAll } from '../lib/engine.js'
import { fail, json } from './_util.js'

export async function GET(request: Request) {
  if (cfg.syncSecret && new URL(request.url).searchParams.get('key') !== cfg.syncSecret) return json({ error: 'forbidden' }, 403)
  try {
    return json(await syncAll())
  } catch (e) {
    return fail(e)
  }
}
