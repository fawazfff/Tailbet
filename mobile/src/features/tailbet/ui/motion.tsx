import * as Haptics from 'expo-haptics'
import type { ReactNode } from 'react'
import { Pressable, type StyleProp, type ViewStyle } from 'react-native'
import Animated, { useAnimatedStyle, useSharedValue, withSpring } from 'react-native-reanimated'

import { SNAP } from '@/features/tailbet/ui/theme'

const AnimatedPressable = Animated.createAnimatedComponent(Pressable)

/** A pressable that gives under the finger and springs back, like a native control. */
export function PressScale({
  children,
  onPress,
  style,
  disabled,
  haptic = true,
  label,
  to = 0.97,
}: {
  children: ReactNode
  onPress?: () => void
  style?: StyleProp<ViewStyle>
  disabled?: boolean
  haptic?: boolean
  label?: string
  to?: number
}) {
  const s = useSharedValue(1)
  const anim = useAnimatedStyle(() => ({ transform: [{ scale: s.get() }] }))
  return (
    <AnimatedPressable
      accessibilityLabel={label}
      accessibilityRole="button"
      disabled={disabled}
      onPress={() => {
        if (haptic) void Haptics.selectionAsync()
        onPress?.()
      }}
      onPressIn={() => s.set(withSpring(to, SNAP))}
      onPressOut={() => s.set(withSpring(1, SNAP))}
      style={[anim, style]}
    >
      {children}
    </AnimatedPressable>
  )
}
