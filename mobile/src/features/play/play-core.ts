import { ed25519 } from '@noble/curves/ed25519.js'
import {
  address,
  appendTransactionMessageInstructions,
  createTransactionMessage,
  getAddressDecoder,
  getBase64EncodedWireTransaction,
  getSignatureFromTransaction,
  lamports,
  pipe,
  setTransactionMessageFeePayerSigner,
  setTransactionMessageLifetimeUsingBlockhash,
  signTransactionMessageWithSigners,
  type Address,
  type SignatureBytes,
  type TransactionPartialSigner,
} from '@solana/kit'
import { LEGACY_MEMO_PROGRAM_ADDRESS_V3, getAddMemoInstruction } from '@solana-program/memo'
import { getTransferSolInstruction } from '@solana-program/system'

import type { SolanaClient } from '@/features/cluster/data-access/create-solana-client'

/**
 * The play wallet: a throwaway devnet key kept on the phone so anyone can try Tailbet in one tap.
 * Signing is plain ed25519 in JavaScript, so it needs no wallet app and no WebCrypto support.
 */
export function randomSeed(): Uint8Array {
  const seed = new Uint8Array(32)
  globalThis.crypto.getRandomValues(seed)
  return seed
}

export function addressOfSeed(seed: Uint8Array): Address {
  return getAddressDecoder().decode(ed25519.getPublicKey(seed))
}

export function signerOfSeed(seed: Uint8Array): TransactionPartialSigner {
  const addr = addressOfSeed(seed)
  return {
    address: addr,
    signTransactions: async (txs) =>
      txs.map((tx) => ({ [addr]: ed25519.sign(tx.messageBytes as unknown as Uint8Array, seed) as SignatureBytes })),
  }
}

/** Same single transaction the wallet path sends: stake into escrow plus the bet memo. */
export async function sendLocalBet({
  seed,
  client,
  escrow,
  marketId,
  side,
  stakeLamports,
}: {
  seed: Uint8Array
  client: SolanaClient
  escrow: string
  marketId: string
  side: 'Y' | 'N'
  stakeLamports: number
}): Promise<string> {
  const signer = signerOfSeed(seed)
  const { value: latestBlockhash } = await client.rpc.getLatestBlockhash({ commitment: 'confirmed' }).send()
  let balance = (await client.rpc.getBalance(signer.address, { commitment: 'confirmed' }).send()).value
  // a brand-new play wallet may still be waiting for its free play SOL to land
  for (let i = 0; i < 8 && balance < BigInt(stakeLamports) + 10_000n; i++) {
    await new Promise((r) => setTimeout(r, 2000))
    balance = (await client.rpc.getBalance(signer.address, { commitment: 'confirmed' }).send()).value
  }
  if (balance < BigInt(stakeLamports) + 10_000n) {
    throw new Error('Not enough play SOL for this stake. Open the Wallet tab and tap Get free SOL.')
  }
  const message = pipe(
    createTransactionMessage({ version: 0 }),
    (m) => setTransactionMessageFeePayerSigner(signer, m),
    (m) => setTransactionMessageLifetimeUsingBlockhash(latestBlockhash, m),
    (m) =>
      appendTransactionMessageInstructions(
        [
          getTransferSolInstruction({ source: signer, destination: address(escrow), amount: lamports(BigInt(stakeLamports)) }),
          { ...getAddMemoInstruction({ memo: `tb1|b|${marketId}|${side}` }), programAddress: LEGACY_MEMO_PROGRAM_ADDRESS_V3 },
        ],
        m,
      ),
  )
  const signed = await signTransactionMessageWithSigners(message)
  await client.rpc
    .sendTransaction(getBase64EncodedWireTransaction(signed), { encoding: 'base64', preflightCommitment: 'confirmed' })
    .send()
  return getSignatureFromTransaction(signed)
}
