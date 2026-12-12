// End-to-end check on devnet with throwaway wallets: market -> bets -> settle -> payout.
// Usage: npm run smoke   (needs outbound access to devnet and CoinGecko; COINGECKO_API_KEY must be set)
import { Connection, Keypair, LAMPORTS_PER_SOL, SystemProgram, Transaction } from '@solana/web3.js'
import bs58 from 'bs58'

// The devnet RPC faucet is closed, so this test needs a throwaway wallet that you fund once at
// https://faucet.solana.com . Put its secret in server/.env.test as SMOKE_ESCROW_SECRET=<base58>.
import { readFileSync, existsSync } from 'node:fs'
const envFile = new URL('../.env.test', import.meta.url)
if (existsSync(envFile)) {
  for (const line of readFileSync(envFile, 'utf8').split('\n')) {
    const m = line.match(/^([A-Z_]+)=(.*)$/)
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim()
  }
}
if (!process.env.SMOKE_ESCROW_SECRET) throw new Error('Set SMOKE_ESCROW_SECRET in server/.env.test (see scripts/keygen.ts)')
const escrowKp = Keypair.fromSecretKey(bs58.decode(process.env.SMOKE_ESCROW_SECRET))
process.env.ESCROW_SECRET_KEY = process.env.SMOKE_ESCROW_SECRET
process.env.DURATIONS = '2'
process.env.MAX_OPEN_MARKETS = '2'
process.env.CLOSE_BUFFER_SEC = '10'
process.env.SETTLE_DELAY_SEC = '20'
process.env.COINGECKO_API_KEY ??= 'proxy-injected'

const { createMarkets, resolveDue } = await import('../lib/engine.js')
const { loadLedger, invalidateLedger } = await import('../lib/ledger.js')
const { memoIx, connection } = await import('../lib/solana.js')
const { encodeBet } = await import('../lib/memo.js')

const c: Connection = connection()
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))

async function fund(kp: Keypair, sol: number) {
  // bettors are funded from the escrow wallet; the escrow itself must already hold devnet SOL
  const tx = new Transaction().add(SystemProgram.transfer({ fromPubkey: escrowKp.publicKey, toPubkey: kp.publicKey, lamports: sol * LAMPORTS_PER_SOL }))
  const bh = await c.getLatestBlockhash('confirmed')
  tx.recentBlockhash = bh.blockhash
  tx.feePayer = escrowKp.publicKey
  tx.sign(escrowKp)
  const sig = await c.sendRawTransaction(tx.serialize())
  await (await import('../lib/solana.js')).pollConfirm(c, sig, bh.lastValidBlockHeight)
}

async function bet(kp: Keypair, id: string, side: 'Y' | 'N', sol: number) {
  const tx = new Transaction().add(
    SystemProgram.transfer({ fromPubkey: kp.publicKey, toPubkey: escrowKp.publicKey, lamports: sol * LAMPORTS_PER_SOL }),
    memoIx(encodeBet(id, side), kp.publicKey),
  )
  const bh = await c.getLatestBlockhash('confirmed')
  tx.recentBlockhash = bh.blockhash
  tx.feePayer = kp.publicKey
  tx.sign(kp)
  const sig = await c.sendRawTransaction(tx.serialize())
  await (await import('../lib/solana.js')).pollConfirm(c, sig, bh.lastValidBlockHeight)
  return sig
}

const ada = Keypair.generate()
const ben = Keypair.generate()
console.log('escrow', escrowKp.publicKey.toBase58())
const bal = await c.getBalance(escrowKp.publicKey)
console.log('escrow balance SOL', bal / 1e9)
if (bal < 1.5 * LAMPORTS_PER_SOL) throw new Error('Fund ' + escrowKp.publicKey.toBase58() + ' with at least 2 devnet SOL at https://faucet.solana.com')
await fund(ada, 0.5)
await fund(ben, 0.5)

const created = await createMarkets()
console.log('created markets', created)
if (!created.length) throw new Error('no market was created')
invalidateLedger()
const id = created[0]
console.log('betting on', id)
await bet(ada, id, 'N', 0.2) // ada says it rugs
await bet(ben, id, 'Y', 0.1) // ben says it survives
invalidateLedger()

let ledger = await loadLedger(0)
let m = ledger.markets.find((x) => x.id === id)!
console.log('bets recorded', m.bets.map((b) => `${b.wallet.slice(0, 4)} ${b.side} ${b.lamports / 1e9}${b.late ? ' LATE' : ''}`))
if (m.bets.length !== 2) throw new Error('expected 2 bets on the ledger')

const wait = (m.deadline + 25) * 1000 - Date.now()
console.log(`waiting ${Math.ceil(wait / 1000)}s for the deadline...`)
await sleep(Math.max(wait, 0))

const before = { ada: await c.getBalance(ada.publicKey), ben: await c.getBalance(ben.publicKey) }
const res = await resolveDue()
console.log('resolved', res)
invalidateLedger()
await sleep(2000)
const after = { ada: await c.getBalance(ada.publicKey), ben: await c.getBalance(ben.publicKey) }
console.log('ada delta SOL', (after.ada - before.ada) / 1e9, '| ben delta SOL', (after.ben - before.ben) / 1e9)
ledger = await loadLedger(0)
m = ledger.markets.find((x) => x.id === id)!
console.log('resolution', m.resolution, 'paid', m.paid)
const again = await resolveDue()
console.log('second resolve pass (must pay nothing new):', again.filter((r) => r.id === id))
