import { useRouter } from 'expo-router'
import { useToast } from 'heroui-native/toast'
import { Platform, Pressable, Text, View } from 'react-native'
import { requestPinWidget } from 'react-native-android-widget'

import { Panel } from '@/features/tailbet/ui/parts'
import { WIDGET_NAME } from '@/widget/widget-task-handler'

function Row({ title, body, action, onPress }: { title: string; body: string; action: string; onPress: () => void }) {
  return (
    <View className="flex-row items-center gap-3">
      <View className="flex-1 gap-0.5">
        <Text className="text-base font-semibold text-neutral-900 dark:text-white">{title}</Text>
        <Text className="text-sm text-neutral-500 dark:text-neutral-400">{body}</Text>
      </View>
      <Pressable
        accessibilityRole="button"
        className="rounded-xl bg-neutral-200 px-4 py-2.5 dark:bg-neutral-800"
        onPress={onPress}
      >
        <Text className="font-semibold text-neutral-900 dark:text-white">{action}</Text>
      </Pressable>
    </View>
  )
}

/** The things only a phone can do, one tap away so nobody has to hunt for them. */
export function PhoneFeatures() {
  const router = useRouter()
  const { toast } = useToast()

  async function addWidget() {
    try {
      const ok = Platform.OS === 'android' && (await requestPinWidget({ widgetName: WIDGET_NAME }))
      if (!ok) {
        toast.show({
          label: 'Add it by hand',
          description: 'Long-press your home screen, tap Widgets, then pick Tailbet.',
          variant: 'warning',
        })
      }
    } catch {
      toast.show({
        label: 'Add it by hand',
        description: 'Long-press your home screen, tap Widgets, then pick Tailbet.',
        variant: 'warning',
      })
    }
  }

  return (
    <Panel>
      <Text className="text-lg font-bold text-neutral-900 dark:text-white">Make it yours</Text>
      <Row
        title="Home-screen widget"
        body="The hottest live market, one glance, no app open."
        action="Add"
        onPress={() => void addWidget()}
      />
      <Row
        title="Scan or paste a coin"
        body="Point the camera at a QR code, or share a coin from X or Telegram into Tailbet."
        action="Check"
        onPress={() => router.push('/check' as never)}
      />
    </Panel>
  )
}
