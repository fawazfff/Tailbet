import { CameraView, useCameraPermissions } from 'expo-camera'
import * as Clipboard from 'expo-clipboard'
import * as Haptics from 'expo-haptics'
import { useRouter } from 'expo-router'
import { useShareIntentContext } from 'expo-share-intent'
import { useEffect, useState } from 'react'
import { ActivityIndicator, Pressable, ScrollView, Text, TextInput, View } from 'react-native'

import { recordCheck } from '@/features/play/habits-store'
import { useCoin } from '@/features/tailbet/data-access/queries'
import { AMBER, Badge, CoingeckoCredit, GREEN, OddsBar, Panel, RED, Stat } from '@/features/tailbet/ui/parts'
import { extractAddress, pct, usd } from '@/features/tailbet/util/format'
import type { Vitals } from '@/lib/api'

interface Flag {
  text: string
  level: 'bad' | 'warn'
}

/** Plain-language red flags from CoinGecko's token data. A signal, never financial advice. */
export function redFlags(v: Vitals): Flag[] {
  const flags: Flag[] = []
  if (v.mintAuthority && v.mintAuthority !== 'no')
    flags.push({ level: 'bad', text: 'The creator can still mint more supply.' })
  if (v.freezeAuthority && v.freezeAuthority !== 'no')
    flags.push({ level: 'bad', text: 'The creator can freeze wallets.' })
  if (v.top10Pct !== null && v.top10Pct > 50)
    flags.push({ level: 'bad', text: `The top 10 wallets hold ${v.top10Pct.toFixed(0)}% of the supply.` })
  if (v.liquidityUsd !== null && v.liquidityUsd < 10_000)
    flags.push({ level: 'warn', text: `Thin liquidity: only ${usd(v.liquidityUsd)} to sell into.` })
  if (v.gtScore !== null && v.gtScore < 50)
    flags.push({ level: 'warn', text: `Low GeckoTerminal score (${v.gtScore.toFixed(0)}/100).` })
  if (v.gtScore === null && v.holders === null)
    flags.push({ level: 'warn', text: 'Brand new: CoinGecko has not scored this token yet.' })
  return flags
}

export function TailbetFeatureCheck() {
  const router = useRouter()
  const [input, setInput] = useState('')
  const [scanning, setScanning] = useState(false)
  const [perm, askPerm] = useCameraPermissions()
  const { hasShareIntent, shareIntent, resetShareIntent } = useShareIntentContext()

  // A coin shared from Telegram, X or a browser (Share > Tailbet) lands here pre-filled.
  useEffect(() => {
    if (!hasShareIntent) return
    const shared = extractAddress(`${shareIntent.text ?? ''} ${shareIntent.webUrl ?? ''}`)
    if (shared) {
      void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
      // eslint-disable-next-line react-hooks/set-state-in-effect -- the shared coin arrives from the OS, an external system
      setInput(shared)
    }
    resetShareIntent()
  }, [hasShareIntent, shareIntent, resetShareIntent])
  const address = extractAddress(input) ?? undefined
  const { data, isFetching, error } = useCoin(address)
  const flags = data ? redFlags(data.vitals) : []
  // checking a coin counts toward your research streak
  const checked = data?.vitals.address
  useEffect(() => {
    if (checked) recordCheck(checked)
  }, [checked])
  const bad = flags.filter((f) => f.level === 'bad').length
  const verdict = bad >= 2 || flags.length >= 4 ? 'HIGH RUG RISK' : flags.length >= 1 ? 'BE CAREFUL' : 'LOOKS HEALTHY'
  const vColor = verdict === 'HIGH RUG RISK' ? RED : verdict === 'BE CAREFUL' ? AMBER : GREEN

  async function startScan() {
    if (!perm?.granted) {
      const r = await askPerm()
      if (!r.granted) return
    }
    setScanning(true)
  }

  return (
    <ScrollView
      className="flex-1 bg-[#F2F2F7] dark:bg-black"
      contentContainerClassName="gap-4 px-4 pb-28 pt-2"
      keyboardShouldPersistTaps="handled"
    >
      <View className="gap-1">
        <Text className="text-3xl font-extrabold text-neutral-900 dark:text-white">Check a coin</Text>
        <Text className="text-base text-neutral-600 dark:text-neutral-300">
          Scan a QR code or paste a Solana token address. Get CoinGecko vitals and what the crowd thinks, in seconds.
        </Text>
      </View>

      {scanning ? (
        <View className="overflow-hidden rounded-2xl" style={{ height: 320 }}>
          <CameraView
            barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
            onBarcodeScanned={({ data: text }) => {
              const a = extractAddress(text)
              if (a) {
                void Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success)
                setInput(a)
                setScanning(false)
              }
            }}
            style={{ flex: 1 }}
          />
        </View>
      ) : null}

      <Panel>
        <TextInput
          autoCapitalize="none"
          autoCorrect={false}
          className="rounded-xl border border-neutral-300 px-3 py-3 text-base text-neutral-900 dark:border-neutral-700 dark:text-white"
          onChangeText={setInput}
          placeholder="Token address"
          placeholderTextColor="#71717A"
          value={input}
        />
        <View className="flex-row gap-3">
          <Pressable
            accessibilityRole="button"
            className="flex-1 items-center rounded-xl bg-green-500 py-3"
            onPress={() => void (scanning ? setScanning(false) : startScan())}
          >
            <Text className="font-bold text-black">{scanning ? 'Close camera' : 'Scan QR'}</Text>
          </Pressable>
          <Pressable
            accessibilityRole="button"
            className="flex-1 items-center rounded-xl border border-neutral-300 py-3 dark:border-neutral-700"
            onPress={() => void Clipboard.getStringAsync().then((t) => setInput(t.trim()))}
          >
            <Text className="font-semibold text-neutral-900 dark:text-white">Paste</Text>
          </Pressable>
        </View>
      </Panel>

      {isFetching ? <ActivityIndicator /> : null}
      {error ? (
        <Panel>
          <Text className="font-semibold text-red-500">Could not check that token</Text>
          <Text className="text-sm text-neutral-600 dark:text-neutral-300">{error.message}</Text>
        </Panel>
      ) : null}

      {data ? (
        <>
          <Panel>
            <View className="flex-row items-center justify-between gap-3">
              <View className="flex-1">
                <Text className="text-2xl font-extrabold text-neutral-900 dark:text-white">${data.vitals.symbol}</Text>
                <Text className="text-sm text-neutral-500 dark:text-neutral-400">{data.vitals.name}</Text>
              </View>
              <Badge color={vColor} text={verdict} />
            </View>
            {flags.length === 0 ? (
              <Text className="text-sm text-neutral-700 dark:text-neutral-300">
                No red flags in the CoinGecko data right now.
              </Text>
            ) : (
              flags.map((f) => (
                <Text key={f.text} className="text-sm" style={{ color: f.level === 'bad' ? RED : AMBER }}>
                  • {f.text}
                </Text>
              ))
            )}
            <View className="flex-row flex-wrap gap-y-3">
              <Stat label="Liquidity" value={usd(data.vitals.liquidityUsd)} />
              <Stat label="24h volume" value={usd(data.vitals.volume24hUsd)} />
              <Stat
                label="Holders"
                value={data.vitals.holders === null ? 'n/a' : data.vitals.holders.toLocaleString('en-US')}
              />
              <Stat
                label="Top 10 hold"
                value={data.vitals.top10Pct === null ? 'n/a' : `${data.vitals.top10Pct.toFixed(0)}%`}
                tone={data.vitals.top10Pct !== null && data.vitals.top10Pct > 50 ? 'bad' : undefined}
              />
              <Stat
                label="Mint authority"
                value={data.vitals.mintAuthority ?? 'n/a'}
                tone={data.vitals.mintAuthority && data.vitals.mintAuthority !== 'no' ? 'bad' : undefined}
              />
              <Stat
                label="Freeze authority"
                value={data.vitals.freezeAuthority ?? 'n/a'}
                tone={data.vitals.freezeAuthority && data.vitals.freezeAuthority !== 'no' ? 'bad' : undefined}
              />
            </View>
          </Panel>

          <Panel>
            <Text className="font-bold text-neutral-900 dark:text-white">What the crowd thinks</Text>
            {data.crowd ? (
              <>
                <OddsBar pYes={data.crowd.pYes} height={14} />
                <Text className="text-sm text-neutral-700 dark:text-neutral-300">
                  {pct(data.crowd.pNo)} of the money says this rugs.
                </Text>
                <Pressable
                  accessibilityRole="button"
                  className="items-center rounded-xl bg-green-500 py-3"
                  onPress={() => router.push(`/market/${data.crowd?.marketId}` as never)}
                >
                  <Text className="font-bold text-black">Open the market</Text>
                </Pressable>
              </>
            ) : (
              <Text className="text-sm text-neutral-600 dark:text-neutral-300">
                No live market on this coin yet. Markets open on the freshest pools.
              </Text>
            )}
          </Panel>
        </>
      ) : null}
      <CoingeckoCredit className="pt-2" />
    </ScrollView>
  )
}
