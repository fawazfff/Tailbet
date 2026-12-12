import * as Haptics from 'expo-haptics'
import type { Address } from '@solana/kit'
import { useQueryClient } from '@tanstack/react-query'
import { useToast } from 'heroui-native/toast'
import { useState } from 'react'
import { ActivityIndicator, Pressable, Text, View } from 'react-native'

import { useAppCluster } from '@/features/cluster/data-access/cluster-provider'
import { sol } from '@/features/tailbet/util/format'
import { Panel } from '@/features/tailbet/ui/parts'
import { useGetBalance } from '@/features/wallet/data-access/use-get-balance'
import { api } from '@/lib/api'

/** Tailbet only ever uses devnet play money. This banner says so and tops the wallet up. */
export function PlayMoneyBanner({ address }: { address: Address }) {
  const { cluster } = useAppCluster()
  const { data, refetch } = useGetBalance(address)
  const { toast } = useToast()
  const qc = useQueryClient()
  const [busy, setBusy] = useState(false)
  const isDevnet = cluster.id === 'solana:devnet'
  const balance = data ? Number(data.value) : null
  const low = balance !== null && balance < 300_000_000

  async function topUp() {
    setBusy(true)
    try {
      const r = await api.faucet(address)
      if (r.sent > 0) {
        void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
        toast.show({
          label: 'Play SOL on the way',
          description: `${sol(r.sent)} of devnet play money.`,
          variant: 'success',
        })
        setTimeout(() => {
          void refetch()
          void qc.invalidateQueries({ queryKey: ['get-balance'] })
        }, 2500)
      } else {
        toast.show({ label: 'No play SOL sent', description: r.reason ?? 'Try again later.', variant: 'warning' })
      }
    } catch (e) {
      toast.show({
        label: 'Could not get play SOL',
        description: e instanceof Error ? e.message : String(e),
        variant: 'danger',
      })
    } finally {
      setBusy(false)
    }
  }

  if (!isDevnet) {
    return (
      <Panel>
        <Text className="font-semibold text-red-500">Switch to Devnet</Text>
        <Text className="text-sm text-neutral-600 dark:text-neutral-300">
          Tailbet runs on devnet play money only. Pick Devnet from the cluster menu in Settings.
        </Text>
      </Panel>
    )
  }

  return (
    <Panel>
      <View className="flex-row items-center justify-between gap-3">
        <View className="flex-1">
          <Text className="text-xs font-semibold uppercase tracking-wider text-neutral-500 dark:text-neutral-400">
            Devnet play money · no real value
          </Text>
          <Text className="text-xl font-bold text-neutral-900 dark:text-white">
            {balance === null ? '…' : sol(balance, 3)}
          </Text>
        </View>
        <Pressable
          accessibilityRole="button"
          className="rounded-xl bg-green-500 px-4 py-2.5"
          disabled={busy}
          onPress={() => void topUp()}
          style={{ opacity: busy ? 0.6 : low ? 1 : 0.85 }}
        >
          {busy ? <ActivityIndicator color="#000" /> : <Text className="font-bold text-black">Get play SOL</Text>}
        </Pressable>
      </View>
    </Panel>
  )
}
