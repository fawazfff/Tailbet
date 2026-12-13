import { Text, View } from 'react-native'

import { useColors } from '@/features/tailbet/ui/theme'
import { Badge, GREEN } from '@/features/tailbet/ui/parts'
import { useGetPrimarySkrDomain } from '@/features/wallet/data-access/use-get-primary-skr-domain'
import { useHasSeekerGenesisToken } from '@/features/wallet/data-access/use-has-seeker-genesis-token'

/** The owner's .skr name and Seeker Genesis badge, when the connected wallet has them. */
export function SeekerLine({ address }: { address: Parameters<typeof useGetPrimarySkrDomain>[0] }) {
  const c = useColors()
  const { data: skr } = useGetPrimarySkrDomain(address)
  const { data: genesis } = useHasSeekerGenesisToken(address)
  if (!skr && !genesis) return null
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
      {skr ? <Text style={{ color: c.label, fontWeight: '700' }}>{skr}</Text> : null}
      {genesis ? <Badge color={GREEN} text="Seeker Genesis holder" /> : null}
    </View>
  )
}
