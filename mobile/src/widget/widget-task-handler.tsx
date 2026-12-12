import { requestWidgetUpdate, type WidgetTaskHandlerProps } from 'react-native-android-widget'

import { api, type MarketView } from '@/lib/api'
import { TailbetWidget, pickHottest } from '@/widget/tailbet-widget'

export const WIDGET_NAME = 'TailbetWidget'

async function currentMarket(): Promise<MarketView | null> {
  try {
    return pickHottest((await api.markets()).markets)
  } catch {
    return null
  }
}

/** Runs headless when Android refreshes the widget (about every 30 min) or the user taps it. */
export async function widgetTaskHandler(props: WidgetTaskHandlerProps) {
  switch (props.widgetAction) {
    case 'WIDGET_ADDED':
    case 'WIDGET_UPDATE':
    case 'WIDGET_RESIZED':
      props.renderWidget(<TailbetWidget market={await currentMarket()} />)
      break
    default:
      break
  }
}

/** Called by the app whenever it has fresh markets, so the home-screen widget never lags the app. */
export async function refreshWidget(markets: MarketView[]) {
  try {
    await requestWidgetUpdate({
      widgetName: WIDGET_NAME,
      renderWidget: () => <TailbetWidget market={pickHottest(markets)} />,
      widgetNotFound: () => undefined,
    })
  } catch {
    // widgets are an extra; never let them break the app
  }
}
