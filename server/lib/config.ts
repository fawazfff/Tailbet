// Central config. Everything secret comes from environment variables, never from the repo.
export const cfg = {
  cgKey: process.env.COINGECKO_API_KEY ?? '',
  cgBase: process.env.COINGECKO_BASE ?? 'https://pro-api.coingecko.com/api/v3',
  rpc: process.env.SOLANA_RPC_URL ?? 'https://api.devnet.solana.com',
  escrowSecret: process.env.ESCROW_SECRET_KEY ?? '',
  syncSecret: process.env.SYNC_SECRET ?? '',
  /** House liquidity per side, in lamports. Makes sure every market has someone to bet against. */
  seedLamports: Number(process.env.SEED_LAMPORTS ?? 50_000_000),
  minBetLamports: 10_000_000, // 0.01 SOL
  maxBetLamports: 500_000_000, // 0.5 SOL
  /** Market lengths in minutes. */
  durations: (process.env.DURATIONS ?? '15').split(',').map(Number),
  maxOpenMarkets: Number(process.env.MAX_OPEN_MARKETS ?? 6),
  /** Pools must hold at least this much liquidity (USD) to get a market. */
  minLiquidityUsd: Number(process.env.MIN_LIQUIDITY_USD ?? 3000),
  /** Betting closes this many seconds before the deadline. */
  closeBufferSec: Number(process.env.CLOSE_BUFFER_SEC ?? 30),
  /** We wait this long after the deadline before reading CoinGecko, so the data has time to settle. */
  settleDelaySec: Number(process.env.SETTLE_DELAY_SEC ?? 60),
  /** If CoinGecko still has no reading this long after the deadline, the market is voided and refunded. */
  voidAfterSec: 900,
  /** A pool "survives" if it keeps at least this fraction of its starting liquidity. */
  survivalRatio: 0.5,
  faucetLamports: 250_000_000, // 0.25 SOL of play money: five 0.05 bets, and the escrow serves twice as many players
  faucetBelowLamports: 150_000_000,
  faucetPerDay: 2,
}

export const MEMO_PROGRAM = 'MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr'
/** Every memo program a wallet or library may use. Newer @solana-program/memo builds default to the last one. */
export const MEMO_PROGRAMS = new Set([
  'Memo1UhkJRfHyvLMcVucJwxXeuD728EqVDDwQDxFMNo',
  MEMO_PROGRAM,
  'Memo4c2pN8afCj432Lb7RMVKi9PbQnnW7ewFFaV3oAH',
])
