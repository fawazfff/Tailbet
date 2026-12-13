import { createMMKV } from 'react-native-mmkv'
import { requestWidgetUpdate, type WidgetTaskHandlerProps } from 'react-native-android-widget'

import { API_URL, type MarketView } from '@/lib/api'
import { TailbetWidget, pickHottest } from '@/widget/tailbet-widget'

export const WIDGET_NAME = 'TailbetWidget'

// The widget runs in its own short-lived JS task, so it keeps the last good reading on disk.
const store = createMMKV({ id: 'tailbet-widget' })
const KEY = 'hottest'

function cached(): MarketView | null {
  try {
    const raw = store.getString(KEY)
    return raw ? (JSON.parse(raw) as MarketView) : null
  } catch {
    return null
  }
}

function remember(m: MarketView | null) {
  try {
    if (m) store.set(KEY, JSON.stringify(m))
  } catch {
    /* ignore */
  }
}

/** Short timeout on purpose: Android kills widget tasks that take too long. */
async function fetchHottest(): Promise<MarketView | null> {
  if (!API_URL) return null
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), 9000)
  try {
    const res = await fetch(`${API_URL}/api/markets`, { signal: ctrl.signal })
    const body = (await res.json()) as { markets: MarketView[] }
    const hot = pickHottest(body.markets)
    remember(hot)
    return hot
  } catch {
    return null
  } finally {
    clearTimeout(timer)
  }
}

/** Runs headless when Android adds, resizes or refreshes the widget. Paints at once, then updates. */
export async function widgetTaskHandler(props: WidgetTaskHandlerProps) {
  switch (props.widgetAction) {
    case 'WIDGET_ADDED':
    case 'WIDGET_UPDATE':
    case 'WIDGET_RESIZED':
    case 'WIDGET_CLICK': {
      props.renderWidget(<TailbetWidget market={cached()} />)
      const fresh = await fetchHottest()
      if (fresh) props.renderWidget(<TailbetWidget market={fresh} />)
      break
    }
    default:
      break
  }
}

/** Called by the app whenever it has fresh markets, so the home-screen widget never lags the app. */
export async function refreshWidget(markets: MarketView[]) {
  try {
    remember(pickHottest(markets))
    await requestWidgetUpdate({
      widgetName: WIDGET_NAME,
      renderWidget: () => <TailbetWidget market={pickHottest(markets)} />,
      widgetNotFound: () => undefined,
    })
  } catch {
    // widgets are an extra; never let them break the app
  }
}
