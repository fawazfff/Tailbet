import { Connection, Keypair, PublicKey, SystemProgram, Transaction, TransactionInstruction } from '@solana/web3.js'
import bs58 from 'bs58'
import { cfg, MEMO_PROGRAM } from './config.js'

let conn: Connection | null = null
export const connection = () => (conn ??= new Connection(cfg.rpc, 'confirmed'))

let kp: Keypair | null = null
export function escrow(): Keypair {
  if (kp) return kp
  const s = cfg.escrowSecret.trim()
  if (!s) throw new Error('ESCROW_SECRET_KEY is not set')
  const bytes = s.startsWith('[') ? Uint8Array.from(JSON.parse(s)) : bs58.decode(s)
  return (kp = Keypair.fromSecretKey(bytes))
}

export const memoIx = (text: string, signer: PublicKey) =>
  new TransactionInstruction({
    programId: new PublicKey(MEMO_PROGRAM),
    keys: [{ pubkey: signer, isSigner: true, isWritable: false }],
    data: Buffer.from(text, 'utf8'),
  })

export async function sendFromEscrow(
  memo: string,
  transfers: { to: string; lamports: number }[] = [],
): Promise<string> {
  const e = escrow()
  const tx = new Transaction()
  for (const t of transfers) {
    tx.add(SystemProgram.transfer({ fromPubkey: e.publicKey, toPubkey: new PublicKey(t.to), lamports: t.lamports }))
  }
  tx.add(memoIx(memo, e.publicKey))
  const c = connection()
  const balance = await c.getBalance(e.publicKey, 'confirmed')
  if (balance < 5_000) {
    throw new Error(`Escrow wallet ${e.publicKey.toBase58()} has no devnet SOL. Fund it at https://faucet.solana.com`)
  }
  const { blockhash, lastValidBlockHeight } = await c.getLatestBlockhash('confirmed')
  tx.recentBlockhash = blockhash
  tx.feePayer = e.publicKey
  tx.sign(e)
  const sig = await c.sendRawTransaction(tx.serialize(), { skipPreflight: false, maxRetries: 3 })
  await pollConfirm(c, sig, lastValidBlockHeight)
  return sig
}

/** Confirm by polling (no WebSocket needed, works behind proxies and on serverless). */
export async function pollConfirm(c: Connection, sig: string, lastValidBlockHeight: number) {
  for (;;) {
    const st = (await c.getSignatureStatuses([sig])).value[0]
    if (st?.err) throw new Error('Transaction failed: ' + JSON.stringify(st.err))
    if (st && (st.confirmationStatus === 'confirmed' || st.confirmationStatus === 'finalized')) return
    if ((await c.getBlockHeight('confirmed')) > lastValidBlockHeight) throw new Error('Transaction expired: ' + sig)
    await new Promise((r) => setTimeout(r, 1500))
  }
}
