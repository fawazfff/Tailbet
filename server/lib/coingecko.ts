// Thin CoinGecko client. The API key lives only here (server side). Never ship it in the APK.
import { cfg } from './config.js'

const NET = 'solana'

async function cg<T>(path: string, params: Record<string, string | number> = {}, tries = 2): Promise<T | null> {
  const url = new URL(cfg.cgBase + path)
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, String(v))
  for (let i = 0; i < tries; i++) {
    const res = await fetch(url, { headers: { 'x-cg-pro-api-key': cfg.cgKey, accept: 'application/json' } })
    if (res.status === 429) {
      await new Promise((r) => setTimeout(r, 1200 * (i + 1)))
      continue
    }
    if (res.status === 404) return null
    if (!res.ok) throw new Error(`CoinGecko ${res.status} for ${path}`)
    return (await res.json()) as T
  }
  return null
}

export interface PoolSnap {
  address: string
  name: string
  baseToken: string
  symbol: string
  image: string | null
  reserveUsd: number | null
  priceUsd: number | null
  createdAt: number // unix seconds
  volumeH1: number
  buysM15: number
  sellsM15: number
  change: { m5: number; h1: number }
}

const num = (v: unknown): number | null => {
  const n = typeof v === 'string' || typeof v === 'number' ? Number(v) : NaN
  return Number.isFinite(n) ? n : null
}

interface RawPool {
  id: string
  attributes: Record<string, any>
  relationships?: { base_token?: { data?: { id: string } } }
}
interface RawList {
  data: RawPool[]
  included?: { id: string; attributes: Record<string, any> }[]
}

function toSnap(p: RawPool, tokens: Map<string, Record<string, any>>): PoolSnap {
  const a = p.attributes
  const baseId = p.relationships?.base_token?.data?.id ?? ''
  const t = tokens.get(baseId)
  return {
    address: a.address ?? p.id.replace(/^solana_/, ''),
    name: a.name,
    baseToken: baseId.replace(/^solana_/, ''),
    symbol: t?.symbol ?? String(a.name ?? '?').split(' / ')[0],
    image: t?.image_url && t.image_url !== 'missing.png' ? t.image_url : null,
    reserveUsd: num(a.reserve_in_usd),
    priceUsd: num(a.base_token_price_usd),
    createdAt: Math.floor(Date.parse(a.pool_created_at) / 1000),
    volumeH1: num(a.volume_usd?.h1) ?? 0,
    buysM15: num(a.transactions?.m15?.buys) ?? 0,
    sellsM15: num(a.transactions?.m15?.sells) ?? 0,
    change: { m5: num(a.price_change_percentage?.m5) ?? 0, h1: num(a.price_change_percentage?.h1) ?? 0 },
  }
}

const tokenMap = (inc?: RawList['included']) => new Map((inc ?? []).map((i) => [i.id, i.attributes]))

/** Newest Solana pools that already hold real liquidity. These become flash markets. */
export async function freshPools(minLiquidityUsd: number): Promise<PoolSnap[]> {
  const r = await cg<RawList>('/onchain/pools/megafilter', {
    networks: NET,
    sort: 'pool_created_at_desc',
    reserve_in_usd_min: minLiquidityUsd,
    include: 'base_token',
    page: 1,
  })
  if (!r) return []
  const tokens = tokenMap(r.included)
  return r.data.map((p) => toSnap(p, tokens))
}

/** Live reading of one pool. null means CoinGecko has no data for it right now. */
export async function poolSnapshot(address: string): Promise<PoolSnap | null> {
  const r = await cg<{ data: RawPool; included?: RawList['included'] }>(`/onchain/networks/${NET}/pools/${address}`, {
    include: 'base_token',
  })
  if (!r?.data) return null
  return toSnap(r.data, tokenMap(r.included))
}

export interface Vitals {
  address: string
  name: string
  symbol: string
  image: string | null
  priceUsd: number | null
  liquidityUsd: number | null
  fdvUsd: number | null
  volume24hUsd: number | null
  gtScore: number | null
  holders: number | null
  top10Pct: number | null
  mintAuthority: string | null
  freezeAuthority: string | null
  topPool: string | null
}

/** Everything the pet-free "vitals" card needs, from three CoinGecko endpoints. */
export async function tokenVitals(address: string): Promise<Vitals | null> {
  const [tok, info, pools] = await Promise.all([
    cg<{ data: { attributes: Record<string, any> } }>(`/onchain/networks/${NET}/tokens/${address}`),
    cg<{ data: { attributes: Record<string, any> } }>(`/onchain/networks/${NET}/tokens/${address}/info`),
    cg<RawList>(`/onchain/networks/${NET}/tokens/${address}/pools`, { page: 1 }),
  ])
  if (!tok && !info) return null
  const t = tok?.data.attributes ?? {}
  const i = info?.data.attributes ?? {}
  return {
    address,
    name: t.name ?? i.name ?? 'Unknown',
    symbol: t.symbol ?? i.symbol ?? '?',
    image: (t.image_url ?? i.image_url) && (t.image_url ?? i.image_url) !== 'missing.png' ? (t.image_url ?? i.image_url) : null,
    priceUsd: num(t.price_usd),
    liquidityUsd: num(t.total_reserve_in_usd),
    fdvUsd: num(t.fdv_usd),
    volume24hUsd: num(t.volume_usd?.h24),
    gtScore: num(i.gt_score),
    holders: num(i.holders?.count),
    top10Pct: num(i.holders?.distribution_percentage?.top_10),
    mintAuthority: i.mint_authority ?? null,
    freezeAuthority: i.freeze_authority ?? null,
    topPool: pools?.data?.[0]?.attributes?.address ?? null,
  }
}

/** Last hour of one-minute closing prices for a pool, oldest first. */
export async function poolChart(address: string): Promise<{ t: number; c: number }[]> {
  const r = await cg<{ data?: { attributes?: { ohlcv_list?: number[][] } } }>(
    `/onchain/networks/${NET}/pools/${address}/ohlcv/minute`,
    { aggregate: 1, limit: 60 },
  )
  const list = r?.data?.attributes?.ohlcv_list ?? []
  return list.map((x) => ({ t: x[0], c: x[4] })).sort((a, b) => a.t - b.t)
}
