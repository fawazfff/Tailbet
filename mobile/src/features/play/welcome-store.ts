import { useSyncExternalStore } from 'react'
import { createMMKV } from 'react-native-mmkv'

const storage = createMMKV({ id: 'tailbet-ui' })
const listeners = new Set<() => void>()

export function markWelcomed() {
  storage.set('welcomed', true)
  listeners.forEach((l) => l())
}

export function useWelcomed(): boolean {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => storage.getBoolean('welcomed') ?? false,
  )
}
