import { getPrimarySkrDomain, getSkrDomains } from '@solana-mobile/skr-domain'
import type { Address } from '@solana/kit'
import { useQuery } from '@tanstack/react-query'

import { mainnetRpc } from '@/features/wallet/data-access/mainnet-rpc'

/**
 * The wallet's .skr name. Most Seeker owners never pick a "primary" name, so when there is none we
 * fall back to the first .skr name the wallet owns.
 */
export async function findSkrName(address: Address): Promise<string | null> {
  const primary = await getPrimarySkrDomain(mainnetRpc, address)
  if (primary) return primary
  const owned = await getSkrDomains(mainnetRpc, address)
  return owned[0] ?? null
}

export function useGetPrimarySkrDomain(address: Address) {
  return useQuery({
    queryFn: () => findSkrName(address),
    queryKey: ['get-primary-skr-domain', address],
    // Names rarely change; don't hit the public mainnet RPC on every mount.
    staleTime: 60 * 60 * 1000,
  })
}
