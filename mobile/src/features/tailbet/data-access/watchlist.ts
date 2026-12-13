import { useSyncExternalStore } from 'react'
import { createMMKV } from 'react-native-mmkv'

const storage = createMMKV({ id: 'tailbet-ui' })
const listeners = new Set<() => void>()
const read = (): string[] => {
  try {
    return JSON.parse(storage.getString('watch') ?? '[]') as string[]
  } catch {
    return []
  }
}

export function toggleWatch(token: string) {
  const cur = read()
  storage.set('watch', JSON.stringify(cur.includes(token) ? cur.filter((t) => t !== token) : [...cur, token]))
  listeners.forEach((l) => l())
}

export function useWatchlist(): string[] {
  const raw = useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => storage.getString('watch') ?? '[]',
  )
  try {
    return JSON.parse(raw) as string[]
  } catch {
    return []
  }
}

/** Remember what we already notified about, so a result or a drop alert only fires once. */
export function alreadyAlerted(key: string): boolean {
  const seen = (storage.getString('alerted') ?? '').split(',')
  if (seen.includes(key)) return true
  storage.set('alerted', [...seen.filter(Boolean).slice(-200), key].join(','))
  return false
}
