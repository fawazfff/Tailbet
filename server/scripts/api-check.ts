// Quick read-only check of the API handlers against live CoinGecko and devnet. Run: npm run check:api
export {}
const c = await import('../api/coin.js')
const r = await c.GET(new Request('http://x/api/coin?address=DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263'))
const j: any = await r.json()
console.log('coin api', r.status, j.vitals?.symbol, j.vitals?.liquidityUsd, 'crowd', j.crowd, j.error ?? '')
const bad = await c.GET(new Request('http://x/api/coin?address=notanaddress'))
console.log('bad address ->', bad.status, await bad.json())
const h = await (await import('../api/health.js')).GET()
console.log('health', h.status, JSON.stringify(await h.json()))
const m = await (await import('../api/markets.js')).GET(new Request('http://x/api/markets'))
console.log('markets', m.status, JSON.stringify(await m.json()).slice(0, 300))
