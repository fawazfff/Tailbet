export const LAMPORTS_PER_SOL = 1_000_000_000

export function sol(lamports: number, digits = 3): string {
  const v = lamports / LAMPORTS_PER_SOL
  return `${Number(v.toFixed(digits))} SOL`
}

export function usd(n: number | null | undefined): string {
  if (n === null || n === undefined) return 'n/a'
  if (n >= 1_000_000) return `$${(n / 1_000_000).toFixed(2)}M`
  if (n >= 10_000) return `$${(n / 1000).toFixed(1)}k`
  if (n >= 1) return `$${Math.round(n).toLocaleString('en-US')}`
  return `$${n.toPrecision(2)}`
}

export function pct(n: number | null | undefined, digits = 0): string {
  return n === null || n === undefined ? 'n/a' : `${(n * 100).toFixed(digits)}%`
}

export function countdown(seconds: number): string {
  if (seconds <= 0) return '0:00'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  return h > 0
    ? `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
    : `${m}:${String(s).padStart(2, '0')}`
}

/** Pulls a Solana address out of a QR code, a solana: link, a pasted URL or plain text. */
export function extractAddress(text: string): string | null {
  const m = text.match(/[1-9A-HJ-NP-Za-km-z]{32,44}/)
  return m ? m[0] : null
}
