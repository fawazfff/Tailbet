import { useQuery } from '@tanstack/react-query'

import { api } from '@/lib/api'

export function useMarkets(wallet?: string) {
  return useQuery({
    queryKey: ['tb-markets', wallet ?? null],
    queryFn: () => api.markets(wallet),
    refetchInterval: 4000,
  })
}

export function usePositions(wallet?: string) {
  return useQuery({
    queryKey: ['tb-positions', wallet ?? null],
    queryFn: () => api.positions(wallet as string),
    enabled: !!wallet,
    refetchInterval: 5000,
  })
}

export function useCoin(address?: string) {
  return useQuery({
    queryKey: ['tb-coin', address ?? null],
    queryFn: () => api.coin(address as string),
    enabled: !!address,
    retry: false,
    staleTime: 10_000,
  })
}

export function useLeaderboard(period: 'week' | 'all' = 'all') {
  return useQuery({ queryKey: ['tb-leaders', period], queryFn: () => api.leaderboard(period), refetchInterval: 15000 })
}
