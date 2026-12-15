import '../global.css'

import Ionicons from '@expo/vector-icons/Ionicons'
import { BlurView } from 'expo-blur'
import { Tabs } from 'expo-router/js-tabs'
import { focusManager } from '@tanstack/react-query'
import { useEffect } from 'react'
import { AppState, StyleSheet, View } from 'react-native'
import type { ComponentProps } from 'react'

import { AppProviders } from '@/features/core/data-access/app-providers'
import { usePlayer } from '@/features/play/use-player'
import { Tour, useToured } from '@/features/play/tour'
import { useAlerts } from '@/features/tailbet/data-access/alerts'
import { useBreakReminder } from '@/features/play/use-break-reminder'
import { Welcome } from '@/features/play/welcome'
import { useWelcomed } from '@/features/play/welcome-store'
import { useTheme } from '@/features/shell/data-access/use-theme'
import { useColors } from '@/features/tailbet/ui/theme'

export default function Layout() {
  return (
    <AppProviders>
      <Gate />
    </AppProviders>
  )
}

function Gate() {
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => focusManager.setFocused(st === 'active'))
    return () => sub.remove()
  }, [])
  const welcomed = useWelcomed()
  const { address } = usePlayer()
  const toured = useToured()
  useAlerts(address)
  useBreakReminder()
  if (!(welcomed || address)) return <Welcome />
  if (!toured) return <Tour />
  return <AppTabs />
}

type IconName = ComponentProps<typeof Ionicons>['name']

function icon(on: IconName, off: IconName) {
  return function TabIcon({ color, focused, size }: { color: unknown; focused: boolean; size: number }) {
    return <Ionicons color={color as string} name={focused ? on : off} size={size} />
  }
}

function AppTabs() {
  const { isDark, navigationHeaderOptions } = useTheme()
  const c = useColors()
  const header = {
    headerShown: true,
    headerShadowVisible: false,
    headerStyle: { backgroundColor: c.bg },
    headerTintColor: c.label,
    headerTitleStyle: navigationHeaderOptions.headerTitleStyle,
  }

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        sceneStyle: { backgroundColor: c.bg },
        tabBarActiveTintColor: c.accent,
        tabBarHideOnKeyboard: true,
        tabBarInactiveTintColor: c.secondary,
        tabBarLabelStyle: { fontSize: 11, fontWeight: '600' },
        tabBarStyle: { position: 'absolute', backgroundColor: 'transparent', borderTopWidth: 0, elevation: 0 },
        // Liquid-glass-style bar: content scrolls under it and shows through the blur.
        tabBarBackground: () => (
          <View style={StyleSheet.absoluteFill}>
            <BlurView
              experimentalBlurMethod="dimezisBlurView"
              intensity={90}
              style={StyleSheet.absoluteFill}
              tint={isDark ? 'systemChromeMaterialDark' : 'systemChromeMaterialLight'}
            />
            <View style={[StyleSheet.absoluteFill, { backgroundColor: c.bg, opacity: 0.82 }]} />
          </View>
        ),
      }}
    >
      <Tabs.Screen name="(markets)" options={{ tabBarIcon: icon('pulse', 'pulse-outline'), title: 'Markets' }} />
      <Tabs.Screen
        name="positions"
        options={{ ...header, tabBarIcon: icon('receipt', 'receipt-outline'), title: 'My bets' }}
      />
      <Tabs.Screen name="(wallet)" options={{ tabBarIcon: icon('wallet', 'wallet-outline'), title: 'Wallet' }} />
      <Tabs.Screen name="check" options={{ ...header, href: null, title: 'Check a coin' }} />
      <Tabs.Screen name="tools" options={{ href: null }} />
    </Tabs>
  )
}
