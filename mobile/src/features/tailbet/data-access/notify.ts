import * as Notifications from 'expo-notifications'
import { Platform } from 'react-native'

// Local notifications need no push server: the phone itself reminds you when your bet settles.
Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldPlaySound: true,
    shouldSetBadge: false,
    shouldShowBanner: true,
    shouldShowList: true,
  }),
})

export async function ensureNotificationPermission(): Promise<boolean> {
  if (Platform.OS === 'android') {
    await Notifications.setNotificationChannelAsync('results', {
      name: 'Bet results',
      // eslint-disable-next-line import/namespace
      importance: Notifications.AndroidImportance.HIGH,
      vibrationPattern: [0, 250, 120, 250],
    })
  }
  const current = await Notifications.getPermissionsAsync()
  if (current.granted) return true
  const asked = await Notifications.requestPermissionsAsync()
  return asked.granted
}

export async function scheduleResultReminder(symbol: string, deadlineUnix: number) {
  if (!(await ensureNotificationPermission())) return
  const fireAt = new Date((deadlineUnix + 90) * 1000)
  if (fireAt.getTime() <= Date.now()) return
  await Notifications.scheduleNotificationAsync({
    content: {
      title: `${symbol} market has settled`,
      body: 'CoinGecko has the final liquidity reading. Open Tailbet to see if you won.',
      sound: true,
    },
    trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: fireAt, channelId: 'results' },
  })
}
