import { useToast } from 'heroui-native/toast'
import { useState } from 'react'
import { ActivityIndicator, Linking, Pressable, Text, View } from 'react-native'

import { usePlayer } from '@/features/play/use-player'
import { Panel } from '@/features/tailbet/ui/parts'
import { WalletUiConnectButton } from '@/features/wallet/ui/wallet-ui-connect-button'

/** Two ways in: one tap with the built-in play wallet, or your own wallet through Mobile Wallet Adapter. */
export function ConnectPanel({ title = 'Start betting' }: { title?: string }) {
  const { connect, startPlaying } = usePlayer()
  const { toast } = useToast()
  const [busy, setBusy] = useState(false)

  async function play() {
    setBusy(true)
    try {
      await startPlaying()
    } catch (e) {
      toast.show({ label: 'Could not start', description: e instanceof Error ? e.message : String(e), variant: 'danger' })
    } finally {
      setBusy(false)
    }
  }

  return (
    <Panel>
      <Text className="text-lg font-bold text-neutral-900 dark:text-white">{title}</Text>
      <Pressable
        accessibilityRole="button"
        className="items-center rounded-2xl bg-green-500 py-4"
        disabled={busy}
        onPress={() => void play()}
        style={{ opacity: busy ? 0.6 : 1 }}
      >
        {busy ? <ActivityIndicator color="#000" /> : <Text className="text-base font-bold text-black">Play instantly</Text>}
      </Pressable>
      <Text className="text-sm text-neutral-500 dark:text-neutral-400">
        Creates a play wallet on this phone and drops in free devnet SOL. Nothing real is at stake.
      </Text>
      <View className="gap-2">
        <WalletUiConnectButton connect={connect} size="lg">
          Connect Phantom, Solflare or Seeker
        </WalletUiConnectButton>
        <Pressable
          accessibilityRole="link"
          onPress={() => void Linking.openURL('https://play.google.com/store/apps/details?id=com.solflare.mobile')}
        >
          <Text className="text-center text-sm text-neutral-500 dark:text-neutral-400">
            Using your own wallet? Switch it to devnet first.
          </Text>
        </Pressable>
      </View>
    </Panel>
  )
}
