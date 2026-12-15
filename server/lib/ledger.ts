// The ledger IS the chain. We rebuild every market, bet and payout from the escrow wallet's
// transaction history, so the server needs no database and anyone can audit it on an explorer.
import type { ConfirmedSignatureInfo, ParsedTransactionWithMeta, PublicKey } from '@solana/web3.js'
import bs58 from 'bs58'
import { cfg, MEMO_PROGRAMS } from './config.js'
import { connection, escrow } from './solana.js'
import { parseMemo, type MarketSpec } from './memo.js'
import type { Outcome, Side } from './math.js'

export interface Bet {
  sig: string
  wallet: string
  side: Side
  lamports: number
  time: number
  late: boolean
}

export interface Market extends MarketSpec {
  createSig: string
  bets: Bet[]
  resolution: { outcome: Outcome; finalReserve: number | null; time: number; sig: string } | null
  /** lamports already paid out per wallet, so a retry never pays twice */
  paid: Record<string, number>
}

export interface FaucetEntry {
  wallet: string
  time: number
}

interface TxRec {
  sig: string
  time: number
  signer: string
  memo: string | null
  transfers: { from: string; to: string; lamports: number }[]
}

const cache = new Map<string, TxRec | null>()

function toRec(sig: string, tx: ParsedTransactionWithMeta | null): TxRec | null {
  if (!tx || tx.meta?.err || !tx.blockTime) return null
  const keys = tx.transaction.message.accountKeys
  const signer = keys.find((k) => k.signer)?.pubkey.toBase58()
  if (!signer) return null
  let memo: string | null = null
  const transfers: TxRec['transfers'] = []
  for (const ix of tx.transaction.message.instructions) {
    if (MEMO_PROGRAMS.has(ix.programId.toBase58())) {
      if ('parsed' in ix && typeof ix.parsed === 'string') memo = ix.parsed
      else if ('data' in ix) memo = new TextDecoder().decode(bs58.decode(ix.data))
    } else if ('parsed' in ix && ix.program === 'system' && ix.parsed?.type === 'transfer') {
      const i = ix.parsed.info
      transfers.push({ from: i.source, to: i.destination, lamports: Number(i.lamports) })
    }
  }
  return { sig, time: tx.blockTime, signer, memo, transfers }
}

async function fetchRecs(sigs: string[]) {
  const c = connection()
  // Public devnet RPC rate-limits batches, so go in small chunks and back off on 429s.
  for (let i = 0; i < sigs.length; i += 5) {
    const chunk = sigs.slice(i, i + 5)
    let txs
    for (let attempt = 0; ; attempt++) {
      try {
        txs = await c.getParsedTransactions(chunk, { commitment: 'confirmed', maxSupportedTransactionVersion: 0 })
        break
      } catch (e) {
        if (attempt >= 6) throw e
        await new Promise((r) => setTimeout(r, 700 * 2 ** attempt))
      }
    }
    // A signature can be listed before its transaction body is readable. Do not remember that miss,
    // or a bet placed a moment ago would stay invisible until the server restarts.
    chunk.forEach((s, j) => {
      if (txs[j]) cache.set(s, toRec(s, txs[j]))
    })
  }
}

/** One settled market, read from the memo text alone (no transaction download), for stats. */
export interface Settled {
  id: string
  prior: number
  deadline: number
  outcome: Outcome
}

export interface Ledger {
  markets: Market[]
  faucet: FaucetEntry[]
  /** every settled market in the listed history, for the rug radar */
  settled: Settled[]
  loadedAt: number
}

let last: Ledger | null = null
let inflight: Promise<Ledger> | null = null

export function loadLedger(maxAgeMs = 8000): Promise<Ledger> {
  if (last && Date.now() - last.loadedAt < maxAgeMs) return Promise.resolve(last)
  return (inflight ??= build().finally(() => (inflight = null)))
}
export const invalidateLedger = () => (last = null)

/** Newest-first signature list of the escrow wallet, kept between requests. Old pages never change. */
let knownSigs: ConfirmedSignatureInfo[] = []
const RECENT = 500 // read every transaction in this window
const MAX_HISTORY = 20_000 // and look this far back for bets

async function listSignatures(me: PublicKey): Promise<ConfirmedSignatureInfo[]> {
  const known = new Set(knownSigs.map((i) => i.signature))
  const fresh: ConfirmedSignatureInfo[] = []
  let before: string | undefined
  for (;;) {
    let page: ConfirmedSignatureInfo[] = []
    for (let attempt = 0; ; attempt++) {
      try {
        page = await connection().getSignaturesForAddress(me, { limit: 1000, before }, 'confirmed')
        break
      } catch (e) {
        if (attempt >= 4) throw e
        await new Promise((r) => setTimeout(r, 700 * 2 ** attempt))
      }
    }
    const cut = page.findIndex((i) => known.has(i.signature))
    fresh.push(...(cut === -1 ? page : page.slice(0, cut)))
    if (cut !== -1 || page.length < 1000 || fresh.length + knownSigs.length >= MAX_HISTORY) break
    before = page[page.length - 1].signature
  }
  knownSigs = [...fresh, ...knownSigs].slice(0, MAX_HISTORY)
  return knownSigs
}

/** The Tailbet memos a signature list entry carries, read without fetching the transaction. */
function memosOf(i: ConfirmedSignatureInfo) {
  return (i.memo ?? '').split('; ').map((t) => parseMemo(t)).filter((m) => m !== null)
}

async function build(): Promise<Ledger> {
  const me = escrow().publicKey
  const infos = (await listSignatures(me)).filter((i) => !i.err)
  // Every market opens and settles on-chain, so the history fills fast. Read the recent window in
  // full; further back, only what history needs: bets, and the markets and payouts they belong to.
  // Memos from the newer memo program are not listed, so read those few transactions first.
  const unlisted = infos.filter((i) => !i.memo).map((i) => i.signature)
  await fetchRecs(unlisted.filter((s) => !cache.has(s)))
  const betMarkets = new Set<string>()
  for (const i of infos) for (const m of memosOf(i)) if (m.kind === 'bet') betMarkets.add(m.marketId)
  for (const s of unlisted) {
    const m = cache.get(s)?.memo
    const parsed = m ? parseMemo(m) : null
    if (parsed?.kind === 'bet') betMarkets.add(parsed.marketId)
  }
  const wanted = infos.filter(
    (i, n) =>
      n < RECENT ||
      !i.memo ||
      memosOf(i).some(
        (m) => m.kind === 'bet' || (m.kind === 'market' && betMarkets.has(m.spec.id)) || (m.kind === 'payout' && betMarkets.has(m.marketId)),
      ),
  )
  const ok = wanted.map((i) => i.signature)
  await fetchRecs(ok.filter((s) => !cache.has(s)))
  const recs = ok
    .map((s) => cache.get(s))
    .filter((r): r is TxRec => !!r)
    .sort((a, b) => a.time - b.time)

  const escrowAddr = me.toBase58()
  const markets = new Map<string, Market>()
  const faucet: FaucetEntry[] = []

  // pass 1: markets (only the escrow itself may create them)
  for (const r of recs) {
    const m = r.memo && parseMemo(r.memo)
    if (m && m.kind === 'market' && r.signer === escrowAddr && !markets.has(m.spec.id)) {
      markets.set(m.spec.id, { ...m.spec, createSig: r.sig, bets: [], resolution: null, paid: {} })
    }
  }
  // pass 2: bets, payouts, faucet
  for (const r of recs) {
    const m = r.memo && parseMemo(r.memo)
    if (!m) continue
    if (m.kind === 'bet') {
      const mk = markets.get(m.marketId)
      if (!mk) continue
      const lamports = r.transfers.filter((t) => t.from === r.signer && t.to === escrowAddr).reduce((s, t) => s + t.lamports, 0)
      if (lamports <= 0) continue
      const outOfRange = lamports < cfg.minBetLamports || lamports > cfg.maxBetLamports
      const late = outOfRange || r.time > mk.deadline - cfg.closeBufferSec || r.time < mk.createdAt - 5
      mk.bets.push({ sig: r.sig, wallet: r.signer, side: m.side, lamports, time: r.time, late })
    } else if (m.kind === 'payout' && r.signer === escrowAddr) {
      const mk = markets.get(m.marketId)
      if (!mk) continue
      mk.resolution ??= { outcome: m.outcome, finalReserve: m.finalReserve, time: r.time, sig: r.sig }
      for (const t of r.transfers) if (t.from === escrowAddr) mk.paid[t.to] = (mk.paid[t.to] ?? 0) + t.lamports
    } else if (m.kind === 'faucet' && r.signer === escrowAddr) {
      for (const t of r.transfers) if (t.from === escrowAddr) faucet.push({ wallet: t.to, time: r.time })
    }
  }
  return (last = { markets: [...markets.values()].sort((a, b) => b.deadline - a.deadline), faucet, settled: settledFrom(infos), loadedAt: Date.now() })
}

function settledFrom(infos: ConfirmedSignatureInfo[]): Settled[] {
  const specs = new Map<string, { prior: number; deadline: number }>()
  const outcomes = new Map<string, Outcome>()
  for (const i of infos) {
    for (const m of memosOf(i)) {
      if (m.kind === 'market') specs.set(m.spec.id, { prior: m.spec.prior, deadline: m.spec.deadline })
      else if (m.kind === 'payout' && !outcomes.has(m.marketId)) outcomes.set(m.marketId, m.outcome)
    }
  }
  const out: Settled[] = []
  for (const [id, outcome] of outcomes) {
    const sp = specs.get(id)
    if (sp) out.push({ id, outcome, ...sp })
  }
  return out
}
