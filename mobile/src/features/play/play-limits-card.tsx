import Ionicons from '@expo/vector-icons/Ionicons'
import { Text, View } from 'react-native'

import { BREAK_CHOICES, LIMIT_CHOICES, setBreakMinutes, setDailyLimit, usePlayLimits } from '@/features/play/habits-store'
import { PressScale } from '@/features/tailbet/ui/motion'
import { useColors } from '@/features/tailbet/ui/theme'
import { sol } from '@/features/tailbet/util/format'

function Chips<T extends number>({ values, value, label, onPick }: { values: T[]; value: T; label: (v: T) => string; onPick: (v: T) => void }) {
  const c = useColors()
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
      {values.map((v) => (
        <PressScale
          key={v}
          onPress={() => onPick(v)}
          haptic
          label={label(v)}
          style={{
            minHeight: 40,
            paddingHorizontal: 14,
            borderRadius: 20,
            justifyContent: 'center',
            backgroundColor: v === value ? c.accent : c.fill,
          }}
        >
          <Text style={{ color: v === value ? c.onAccent : c.label, fontWeight: '600' }}>{label(v)}</Text>
        </PressScale>
      ))}
    </View>
  )
}

/** Responsible play: your own daily bet limit and a break reminder. Stored on this phone. */
export function PlayLimitsCard() {
  const c = useColors()
  const { dailyLimitSol, breakMinutes, stakedTodayLamports } = usePlayLimits()
  return (
    <View style={{ backgroundColor: c.card, borderRadius: 22, borderCurve: 'continuous', padding: 18, gap: 14 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Ionicons name="shield-checkmark-outline" size={20} color={c.accent} />
        <Text style={{ color: c.label, fontSize: 18, fontWeight: '700' }}>Play limits</Text>
      </View>
      <Text style={{ color: c.secondary, fontSize: 14 }}>
        Tailbet is a game with devnet play money. Set your own limits anyway: they work like they would with real money.
      </Text>

      <View style={{ gap: 8 }}>
        <Text style={{ color: c.label, fontWeight: '600' }}>Daily bet limit</Text>
        <Chips values={LIMIT_CHOICES} value={dailyLimitSol} label={(v) => (v ? `${v} SOL` : 'No limit')} onPick={setDailyLimit} />
        <Text style={{ color: c.secondary, fontSize: 13 }}>
          Staked today: {sol(stakedTodayLamports)}
          {dailyLimitSol ? ` of ${dailyLimitSol} SOL. Resets at midnight UTC.` : '.'}
        </Text>
      </View>

      <View style={{ gap: 8 }}>
        <Text style={{ color: c.label, fontWeight: '600' }}>Break reminder</Text>
        <Chips values={BREAK_CHOICES} value={breakMinutes} label={(v) => (v ? `${v} min` : 'Off')} onPick={setBreakMinutes} />
        <Text style={{ color: c.secondary, fontSize: 13 }}>A gentle nudge to take a break after this much time in the app.</Text>
      </View>
    </View>
  )
}
