import '../global.css'

import Ionicons from '@expo/vector-icons/Ionicons'
import { Tabs } from 'expo-router/js-tabs'
import type { ComponentProps } from 'react'

import { AppProviders } from '@/features/core/data-access/app-providers'
import { useTheme } from '@/features/shell/data-access/use-theme'

export default function Layout() {
  return (
    <AppProviders>
      <AppTabs />
    </AppProviders>
  )
}

type IconName = ComponentProps<typeof Ionicons>['name']

function icon(on: IconName, off: IconName) {
  return function TabIcon({ color, focused, size }: { color: unknown; focused: boolean; size: number }) {
    return <Ionicons color={color as string} name={focused ? on : off} size={size} />
  }
}

function AppTabs() {
  const { backgroundColor, isDark, mutedColor, navigationHeaderOptions } = useTheme()
  const header = {
    headerShown: true,
    headerShadowVisible: false,
    headerStyle: navigationHeaderOptions.headerStyle,
    headerTintColor: navigationHeaderOptions.headerTintColor,
    headerTitleStyle: navigationHeaderOptions.headerTitleStyle,
  }

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        sceneStyle: { backgroundColor },
        tabBarActiveTintColor: '#22C55E',
        tabBarHideOnKeyboard: true,
        tabBarInactiveTintColor: mutedColor,
        tabBarStyle: { backgroundColor, borderTopColor: isDark ? '#1F2937' : '#E5E7EB' },
      }}
    >
      <Tabs.Screen name="(markets)" options={{ tabBarIcon: icon('pulse', 'pulse-outline'), title: 'Markets' }} />
      <Tabs.Screen
        name="positions"
        options={{ ...header, tabBarIcon: icon('receipt', 'receipt-outline'), title: 'My bets' }}
      />
      <Tabs.Screen
        name="check"
        options={{ ...header, tabBarIcon: icon('scan', 'scan-outline'), title: 'Check a coin' }}
      />
      <Tabs.Screen name="(wallet)" options={{ tabBarIcon: icon('wallet', 'wallet-outline'), title: 'Wallet' }} />
      <Tabs.Screen name="settings" options={{ tabBarIcon: icon('settings', 'settings-outline'), title: 'Settings' }} />
      <Tabs.Screen name="tools" options={{ href: null }} />
    </Tabs>
  )
}
