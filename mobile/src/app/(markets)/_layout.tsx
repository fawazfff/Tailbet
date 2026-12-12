import { Stack } from 'expo-router/stack'

import { useTheme } from '@/features/shell/data-access/use-theme'
import { ShellUiHeaderTitle } from '@/features/shell/ui/shell-ui-page-header'

export default function MarketsLayout() {
  const { foregroundColor, navigationHeaderOptions, tintColor } = useTheme()

  return (
    <Stack screenOptions={{ gestureEnabled: true, ...navigationHeaderOptions }}>
      <Stack.Screen
        name="index"
        options={{
          headerTitle: () => (
            <ShellUiHeaderTitle foregroundColor={foregroundColor} icon="pulse" tintColor={tintColor} title="Tailbet" />
          ),
          title: 'Tailbet',
        }}
      />
      <Stack.Screen name="market/[id]" options={{ title: 'Market' }} />
    </Stack>
  )
}
