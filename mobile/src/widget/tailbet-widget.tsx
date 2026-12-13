import { FlexWidget, TextWidget } from 'react-native-android-widget'

import type { MarketView } from '@/lib/api'

const GREEN = '#22C55E'
const RED = '#EF4444'
const BG = '#0B0F0C'
const MUTED = '#9CA3AF'

function clock(unix: number) {
  const d = new Date(unix * 1000)
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

/** The hottest live market: most money in the pool. */
export function pickHottest(markets: MarketView[]): MarketView | null {
  const open = markets.filter((m) => m.status === 'open')
  if (open.length === 0) return null
  return open.reduce((a, b) => (b.pools.yes + b.pools.no > a.pools.yes + a.pools.no ? b : a))
}

export function TailbetWidget({ market }: { market: MarketView | null }) {
  if (!market) {
    return (
      <FlexWidget
        clickAction="OPEN_APP"
        style={{
          height: 'match_parent',
          width: 'match_parent',
          backgroundColor: BG,
          borderRadius: 24,
          padding: 14,
          justifyContent: 'center',
        }}
      >
        <TextWidget style={{ fontSize: 12, color: GREEN, fontWeight: 'bold' }} text="TAILBET" />
        <TextWidget style={{ fontSize: 16, color: '#FFFFFF', fontWeight: 'bold' }} text="Loading markets…" />
        <TextWidget style={{ fontSize: 11, color: MUTED }} text="Tap to open Tailbet. Data by Coingecko API" />
      </FlexWidget>
    )
  }

  const yes = Math.round(market.pools.pYes * 100)
  const no = 100 - yes
  const kept = market.live?.retention
  const keptText = kept == null ? 'Waiting for CoinGecko' : `Liquidity kept: ${Math.round(kept * 100)}%`

  return (
    <FlexWidget
      clickAction="OPEN_URI"
      clickActionData={{ uri: `tailbet://market/${market.id}` }}
      style={{
        height: 'match_parent',
        width: 'match_parent',
        backgroundColor: BG,
        borderRadius: 24,
        padding: 14,
        justifyContent: 'space-between',
      }}
    >
      <FlexWidget style={{ flexDirection: 'row', justifyContent: 'space-between', width: 'match_parent' }}>
        <TextWidget style={{ fontSize: 12, color: GREEN, fontWeight: 'bold' }} text="TAILBET" />
        <TextWidget style={{ fontSize: 12, color: MUTED }} text={`closes ${clock(market.deadline)}`} />
      </FlexWidget>

      <TextWidget
        style={{ fontSize: 24, color: '#FFFFFF', fontWeight: 'bold' }}
        text={`$${market.symbol}`}
        maxLines={1}
      />

      <FlexWidget style={{ width: 'match_parent' }}>
        <FlexWidget style={{ flexDirection: 'row', justifyContent: 'space-between', width: 'match_parent' }}>
          <TextWidget style={{ fontSize: 13, color: GREEN, fontWeight: 'bold' }} text={`Survives ${yes}%`} />
          <TextWidget style={{ fontSize: 13, color: RED, fontWeight: 'bold' }} text={`Rugs ${no}%`} />
        </FlexWidget>
        <FlexWidget
          style={{ flexDirection: 'row', width: 'match_parent', height: 8, borderRadius: 4, overflow: 'hidden' }}
        >
          <FlexWidget style={{ flex: Math.max(yes, 2), height: 'match_parent', backgroundColor: GREEN }} />
          <FlexWidget style={{ flex: Math.max(no, 2), height: 'match_parent', backgroundColor: RED }} />
        </FlexWidget>
      </FlexWidget>

      <TextWidget style={{ fontSize: 11, color: MUTED }} text={`${keptText}  ·  Data by Coingecko API`} maxLines={1} />
    </FlexWidget>
  )
}
