import { getBase58Decoder, getBase58Encoder } from '@solana/kit'
import { useSyncExternalStore } from 'react'
import { createMMKV } from 'react-native-mmkv'

import { randomSeed } from '@/features/play/play-core'

// A devnet play-money key, kept on the phone. It never holds anything of real value.
const storage = createMMKV({ id: 'tailbet-play' })
const KEY = 'seed'
const listeners = new Set<() => void>()
const emit = () => listeners.forEach((l) => l())

export function getPlaySeed(): Uint8Array | null {
  const raw = storage.getString(KEY)
  return raw ? new Uint8Array(getBase58Encoder().encode(raw)) : null
}

export function createPlayWallet(): Uint8Array {
  const existing = getPlaySeed()
  if (existing) return existing
  const seed = randomSeed()
  storage.set(KEY, getBase58Decoder().decode(seed))
  emit()
  return seed
}

export function forgetPlayWallet() {
  storage.remove(KEY)
  emit()
}

export function usePlaySeedString(): string | undefined {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb)
      return () => listeners.delete(cb)
    },
    () => storage.getString(KEY),
  )
}
