import { useRouter } from 'expo-router'
import { Pressable, Text, View } from 'react-native'

import { Panel } from '@/features/tailbet/ui/parts'

/** Check any coin by pasting an address, scanning a QR code or sharing it from X or Telegram. */
export function PhoneFeatures() {
  const router = useRouter()
  return (
    <Panel>
      <View className="flex-row items-center gap-3">
        <View className="flex-1 gap-0.5">
          <Text className="text-base font-semibold text-neutral-900 dark:text-white">Got a coin in mind?</Text>
          <Text className="text-sm text-neutral-500 dark:text-neutral-400">
            Paste its address, scan a QR code, or share it from X or Telegram.
          </Text>
        </View>
        <Pressable
          accessibilityRole="button"
          className="min-h-11 justify-center rounded-xl bg-neutral-200 px-4 dark:bg-neutral-800"
          onPress={() => router.push('/check' as never)}
        >
          <Text className="font-semibold text-neutral-900 dark:text-white">Check it</Text>
        </Pressable>
      </View>
    </Panel>
  )
}
