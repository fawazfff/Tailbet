import type { Address } from '@solana/kit'
import { getBase58Encoder } from '@solana/kit'
import { useMobileWallet } from '@wallet-ui/react-native-kit'
import { useCallback, useMemo } from 'react'

import type { SolanaClient } from '@/features/cluster/data-access/create-solana-client'
import { addressOfSeed, sendLocalBet } from '@/features/play/play-core'
import { createPlayWallet, forgetPlayWallet, getPlaySeed, usePlaySeedString } from '@/features/play/play-store'
import { placeBet } from '@/features/tailbet/data-access/place-bet'
import { api, type Side } from '@/lib/api'

export type PlayerKind = 'wallet' | 'play'

/**
 * The person using the app. Either they connected a real wallet (Phantom, Solflare, Seeker) through
 * Mobile Wallet Adapter, or they tapped "Play instantly" and use the on-phone devnet play wallet.
 */
export function usePlayer() {
  const mobile = useMobileWallet()
  const seedString = usePlaySeedString()
  const seed = useMemo(() => (seedString ? new Uint8Array(getBase58Encoder().encode(seedString)) : null), [seedString])

  const kind: PlayerKind | null = mobile.account ? 'wallet' : seed ? 'play' : null
  const address: Address | undefined = mobile.account?.address ?? (seed ? addressOfSeed(seed) : undefined)

  const startPlaying = useCallback(async () => {
    const s = createPlayWallet()
    // free devnet play money so the first bet works straight away
    await api.faucet(addressOfSeed(s)).catch(() => undefined)
  }, [])

  const bet = useCallback(
    async (args: { client: SolanaClient; escrow: string; marketId: string; side: Side; stakeLamports: number }) => {
      if (mobile.account) {
        return placeBet({ account: mobile.account, getTransactionSigner: mobile.getTransactionSigner, ...args })
      }
      const key = seed ?? getPlaySeed()
      if (!key) throw new Error('Connect a wallet or tap Play instantly first.')
      return sendLocalBet({ seed: key, ...args })
    },
    [mobile.account, mobile.getTransactionSigner, seed],
  )

  return {
    address,
    kind,
    connect: mobile.connect,
    startPlaying,
    forgetPlayWallet,
    bet,
  }
}
