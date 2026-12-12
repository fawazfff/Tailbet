/**
 * Android opens the app with a special deep link when a coin is shared into Tailbet
 * (Telegram, X, a browser: Share > Tailbet). Send those straight to the coin checker.
 */
export function redirectSystemPath({ path }: { path: string; initial: boolean }) {
  try {
    if (path.includes('dataUrl=') || path.includes('expo-share-intent')) return '/check'
    return path
  } catch {
    return '/'
  }
}
