// Tailbet talks to ONE backend: our own proxy. No CoinGecko key ever ships in this APK.
export const API_URL = (process.env.EXPO_PUBLIC_API_URL ?? '').replace(/\/$/, '')

export type Side = 'Y' | 'N'
export type Outcome = Side | 'V'

export interface Pools {
  yes: number
  no: number
  pYes: number
  pNo: number
}

export interface MarketView {
  id: string
  pool: string
  baseToken: string
  symbol: string
  image: string | null
  question: string
  createdAt: number
  deadline: number
  closesAt: number
  status: 'open' | 'closed' | 'resolved'
  l0: number
  seed: number
  pools: Pools
  bettors: number
  quoteYes: number
  quoteNo: number
  live: {
    reserveUsd: number | null
    priceUsd: number | null
    retention: number | null
    volumeH1: number
    buysM15: number
    sellsM15: number
    change: { m5: number; h1: number }
  } | null
  resolution: { outcome: Outcome; finalReserve: number | null; at: number; sig: string; autopsy: string | null } | null
  mine: { sig: string; side: Side; lamports: number; late: boolean }[]
  createSig: string
}

export interface MarketsResponse {
  now: number
  escrow: string
  limits: { min: number; max: number; closeBufferSec: number }
  markets: MarketView[]
  /** how new coins did over the last day, and how often the odds called it */
  radar?: Radar
}

export interface Radar {
  hours: number
  settled: number
  ruggedPct: number | null
  oddsRightPct: number | null
}

export interface Position {
  marketId: string
  symbol: string
  deadline: number
  bets: { sig: string; side: Side; lamports: number; late: boolean }[]
  staked: number
  due: number
  paid: number
  result: 'pending' | 'won' | 'lost' | 'refunded'
  outcome: Outcome | null
  autopsy: string | null
}

export interface Leader {
  wallet: string
  net: number
  wins: number
  losses: number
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

export interface CoinResponse {
  vitals: Vitals
  crowd: (Pools & { marketId: string }) | null
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  if (!API_URL) throw new Error('This build has no backend URL. Set EXPO_PUBLIC_API_URL and rebuild.')
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), 40_000)
  try {
    const res = await fetch(`${API_URL}${path}`, {
      ...init,
      signal: ctrl.signal,
      headers: { 'content-type': 'application/json', ...(init?.headers ?? {}) },
    })
    const text = await res.text()
    let body: unknown = {}
    try {
      body = JSON.parse(text)
    } catch {
      /* not JSON */
    }
    if (!res.ok) {
      throw new Error((body as { error?: string }).error ?? `Server answered ${res.status} for ${path}`)
    }
    return body as T
  } catch (e) {
    const host = API_URL.replace(/^https?:\/\//, '')
    if (e instanceof Error && e.name === 'AbortError') throw new Error(`${host} took too long to answer. Pull down to retry.`)
    throw new Error(`${e instanceof Error ? e.message : String(e)} (server: ${host})`)
  } finally {
    clearTimeout(timer)
  }
}

export const api = {
  markets: (wallet?: string) => request<MarketsResponse>(`/api/markets${wallet ? `?wallet=${wallet}` : ''}`),
  positions: (wallet: string) => request<{ positions: Position[] }>(`/api/positions?wallet=${wallet}`),
  leaderboard: (period: 'week' | 'all' = 'all') =>
    request<{ leaders: Leader[]; season: { start: number; end: number } | null }>(`/api/leaderboard?period=${period}`),
  chart: (pool: string) => request<{ points: { t: number; c: number }[] }>(`/api/chart?pool=${pool}`),
  coin: (address: string) => request<CoinResponse>(`/api/coin?address=${address}`),
  faucet: (wallet: string) =>
    request<{ sent: number; reason?: string; sig?: string }>('/api/faucet', {
      method: 'POST',
      body: JSON.stringify({ wallet }),
    }),
}
