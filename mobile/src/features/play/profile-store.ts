import { useSyncExternalStore } from 'react'
import { createMMKV } from 'react-native-mmkv'

const storage = createMMKV({ id: 'tailbet-ui' })
const listeners = new Set<() => void>()

export function setUsername(name: string) {
  storage.set('username', name.trim().slice(0, 20))
  listeners.forEach((l) => l())
}

export function useUsername(): string {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => storage.getString('username') ?? '',
  )
}
