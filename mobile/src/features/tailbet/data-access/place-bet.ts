import type { Account } from '@wallet-ui/react-native-kit'
import {
  address,
  appendTransactionMessageInstructions,
  assertIsTransactionMessageWithSingleSendingSigner,
  compileTransactionMessage,
  createTransactionMessage,
  getBase58Decoder,
  getBase64Decoder,
  getCompiledTransactionMessageEncoder,
  lamports,
  pipe,
  setTransactionMessageFeePayerSigner,
  setTransactionMessageLifetimeUsingBlockhash,
  signAndSendTransactionMessageWithSigners,
  type Address,
  type TransactionMessageBytesBase64,
  type TransactionSendingSigner,
} from '@solana/kit'
import { LEGACY_MEMO_PROGRAM_ADDRESS_V3, getAddMemoInstruction } from '@solana-program/memo'
import { getTransferSolInstruction } from '@solana-program/system'

import type { SolanaClient } from '@/features/cluster/data-access/create-solana-client'
import { assertCanPayTransactionFee } from '@/features/wallet/util/assert-can-pay-transaction-fee'
import type { Side } from '@/lib/api'

/**
 * One transaction does the whole bet: move the stake into the escrow wallet and write
 * `tb1|b|<market>|<side>` as a memo. The server rebuilds the market from these public transactions.
 */
export async function placeBet({
  account,
  client,
  escrow,
  getTransactionSigner,
  marketId,
  side,
  stakeLamports,
}: {
  account: Account
  client: SolanaClient
  escrow: string
  getTransactionSigner: (address: Address, minContextSlot: bigint) => TransactionSendingSigner
  marketId: string
  side: Side
  stakeLamports: number
}) {
  const {
    context: { slot: minContextSlot },
    value: latestBlockhash,
  } = await client.rpc.getLatestBlockhash({ commitment: 'confirmed' }).send()
  const signer = getTransactionSigner(account.address, minContextSlot)
  const message = pipe(
    createTransactionMessage({ version: 0 }),
    (m) => setTransactionMessageFeePayerSigner(signer, m),
    (m) => setTransactionMessageLifetimeUsingBlockhash(latestBlockhash, m),
    (m) =>
      appendTransactionMessageInstructions(
        [
          getTransferSolInstruction({
            source: signer,
            destination: address(escrow),
            amount: lamports(BigInt(stakeLamports)),
          }),
          { ...getAddMemoInstruction({ memo: `tb1|b|${marketId}|${side}` }), programAddress: LEGACY_MEMO_PROGRAM_ADDRESS_V3 },
        ],
        m,
      ),
  )

  assertIsTransactionMessageWithSingleSendingSigner(message)

  const encoded = getCompiledTransactionMessageEncoder().encode(compileTransactionMessage(message))
  const [{ value: balance }, { value: fee }] = await Promise.all([
    client.rpc.getBalance(signer.address, { commitment: 'confirmed' }).send(),
    client.rpc
      .getFeeForMessage(getBase64Decoder().decode(encoded) as TransactionMessageBytesBase64, {
        commitment: 'confirmed',
      })
      .send(),
  ])
  assertCanPayTransactionFee({ balance, fee })
  if (balance < BigInt(stakeLamports) + (fee ?? 0n)) {
    throw new Error('Not enough play SOL for this stake. Tap "Get play SOL" first.')
  }

  const signatureBytes = await signAndSendTransactionMessageWithSigners(message)
  const signature = getBase58Decoder().decode(signatureBytes)
  if (!signature) throw new Error('The wallet returned no signature.')
  return signature
}
