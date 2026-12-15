import { useEffect } from 'react'
import { Alert, AppState } from 'react-native'

import { playLimits } from '@/features/play/habits-store'

/**
 * Counts time with the app open. When it passes the player's break reminder, it says so once
 * and starts counting again. Ten minutes away from the app starts a fresh session.
 */
export function useBreakReminder() {
  useEffect(() => {
    let activeMs = 0
    let since = AppState.currentState === 'active' ? Date.now() : 0
    let leftAt = 0
    const sub = AppState.addEventListener('change', (st) => {
      if (st === 'active') {
        if (leftAt && Date.now() - leftAt > 10 * 60_000) activeMs = 0
        since = Date.now()
      } else if (since) {
        activeMs += Date.now() - since
        since = 0
        leftAt = Date.now()
      }
    })
    const timer = setInterval(() => {
      const { breakMinutes } = playLimits()
      if (!breakMinutes || !since) return
      const total = activeMs + (Date.now() - since)
      if (total < breakMinutes * 60_000) return
      activeMs = 0
      since = Date.now()
      Alert.alert(
        'Time for a break?',
        `You've been in Tailbet for ${breakMinutes} minutes. Your open bets settle on their own, and you'll get a notification with the result.`,
        [{ text: 'Keep playing', style: 'cancel' }, { text: 'Take a break', style: 'default' }],
      )
    }, 20_000)
    return () => {
      sub.remove()
      clearInterval(timer)
    }
  }, [])
}
