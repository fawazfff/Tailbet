// Healthy habits, stored on the phone only: a research streak for checking coins, and the
// player's own play limits (daily bet limit and a break reminder). Nothing here pushes anyone
// to bet more: the streak counts coins you looked into, not bets.
import { useSyncExternalStore } from 'react'
import { createMMKV } from 'react-native-mmkv'

const storage = createMMKV({ id: 'tailbet-habits' })
const listeners = new Set<() => void>()
let version = 0
const changed = () => {
  version++
  listeners.forEach((l) => l())
}
const subscribe = (cb: () => void) => {
  listeners.add(cb)
  return () => listeners.delete(cb)
}
const useVersion = () => useSyncExternalStore(subscribe, () => version)

export const CHECKS_FOR_STREAK = 3

const dayKey = (d = new Date()) => d.toISOString().slice(0, 10) // UTC day
const daysAgo = (n: number) => dayKey(new Date(Date.now() - n * 86400_000))
const readList = (key: string): string[] => {
  try {
    return JSON.parse(storage.getString(key) ?? '[]') as string[]
  } catch {
    return []
  }
}

/** Remember that you looked into a coin today (opened its market or checked it). */
export function recordCheck(token: string) {
  const key = `checks:${dayKey()}`
  const list = readList(key)
  if (list.includes(token)) return
  storage.set(key, JSON.stringify([...list, token].slice(-100)))
  changed()
}

/** Coins checked today, and how many days in a row you checked at least 3. */
export function researchStats() {
  const today = readList(`checks:${dayKey()}`).length
  let streak = 0
  // today still counts as "in progress": a streak that ran until yesterday is alive
  for (let n = today >= CHECKS_FOR_STREAK ? 0 : 1; n < 400; n++) {
    if (readList(`checks:${daysAgo(n)}`).length >= CHECKS_FOR_STREAK) streak++
    else break
  }
  return { today, streak }
}

export function useResearch() {
  useVersion()
  return researchStats()
}

// ---- play limits ----

export const LIMIT_CHOICES = [0, 0.1, 0.25, 0.5, 1] // SOL a day, 0 = no limit
export const BREAK_CHOICES = [0, 15, 30, 60] // minutes, 0 = off

export function setDailyLimit(sol: number) {
  storage.set('dailyLimitSol', sol)
  changed()
}
export function setBreakMinutes(min: number) {
  storage.set('breakMinutes', min)
  changed()
}

/** Remember what you staked today, to keep you inside your own daily limit. */
export function recordStake(lamports: number) {
  const key = `staked:${dayKey()}`
  storage.set(key, (storage.getNumber(key) ?? 0) + lamports)
  changed()
}

export function playLimits() {
  return {
    dailyLimitSol: storage.getNumber('dailyLimitSol') ?? 0,
    breakMinutes: storage.getNumber('breakMinutes') ?? 0,
    stakedTodayLamports: storage.getNumber(`staked:${dayKey()}`) ?? 0,
  }
}

export function usePlayLimits() {
  useVersion()
  return playLimits()
}

/** Whether a new stake fits under the daily limit. */
export function checkLimit(stakeLamports: number): { ok: true } | { ok: false; leftLamports: number; limitSol: number } {
  const { dailyLimitSol, stakedTodayLamports } = playLimits()
  if (!dailyLimitSol) return { ok: true }
  const limit = Math.round(dailyLimitSol * 1e9)
  if (stakedTodayLamports + stakeLamports <= limit) return { ok: true }
  return { ok: false, leftLamports: Math.max(0, limit - stakedTodayLamports), limitSol: dailyLimitSol }
}
