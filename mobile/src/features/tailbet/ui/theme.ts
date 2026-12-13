import { useUniwind } from 'uniwind'

/** Semantic colours, light and dark. Text pairs were contrast-checked (WCAG AA, 4.5:1 or better). */
export const palette = {
  light: {
    bg: '#F2F2F7',
    card: '#FFFFFF',
    label: '#000000',
    secondary: '#5C5C61',
    sep: 'rgba(60,60,67,0.16)',
    fill: 'rgba(120,120,128,0.12)',
    accent: '#0062CC',
    onAccent: '#FFFFFF',
    green: '#1B7A31',
    red: '#C3231B',
  },
  dark: {
    bg: '#000000',
    card: '#1C1C1E',
    label: '#FFFFFF',
    secondary: '#9C9CA3',
    sep: 'rgba(84,84,88,0.55)',
    fill: 'rgba(120,120,128,0.24)',
    accent: '#4DA3FF',
    onAccent: '#000000',
    green: '#32D74B',
    red: '#FF6B63',
  },
}

export type Colors = typeof palette.dark

export function useColors(): Colors {
  const { theme } = useUniwind()
  return theme === 'light' ? palette.light : palette.dark
}

/** One spring vocabulary for the whole app. */
export const SNAP = { duration: 380, dampingRatio: 1 } as const
