<p align="center"><img src="docs/icon.png" width="120" alt="Tailbet app icon"></p>

# Tailbet

**Bet on whether a brand-new Solana coin survives the hour. Hold it? Bet against it and you're hedged.**

Tailbet is a native Android app (Expo / React Native) for Seeker and any Android phone. Every few minutes it opens a
flash market on the freshest Solana pools, straight from CoinGecko: *"Will this coin keep at least 50% of its starting
liquidity by the deadline?"* You bet with devnet play money, the crowd's money becomes the odds, and CoinGecko's own
data settles the market and pays the winners automatically.

Built for the **Long Tail** hackathon (CoinGecko API x Superteam), Seeker Mobile Apps track. Everything in this repo was
built from 1 December 2026; it is a new project.

> Devnet play money only. Nothing in Tailbet has real monetary value.

## Why it exists

Most Solana memecoins die within hours, and nobody can see that coming from a price chart. The *crowd's money* is a
better rug signal than any single score, and betting that a coin rugs is also the cheapest insurance on a bag you hold.
So every fresh coin that CoinGecko lists gets a market, and the odds become a live "rug probability" you can read in a
second.

## What you can do

| | |
|---|---|
| **Markets** | Flash markets (15 and 60 minutes) auto-created from CoinGecko's newest Solana pools with real liquidity. Live liquidity retention, volume, buys vs sells, crowd odds and payout multipliers on every card. |
| **Bet** | Connect with Mobile Wallet Adapter (or Seeker's built-in wallet), pick a stake, tap *Survives* or *Rugs*. One signed transaction moves your stake to escrow and records your bet on-chain. |
| **Settle and get paid** | After the deadline the backend reads CoinGecko again, decides the outcome, and pays winners from escrow. Every market, bet and payout is a public devnet transaction. |
| **Check a coin** | Point the camera at a token QR code (or paste an address): CoinGecko vitals (liquidity, holders, top-10 share, mint and freeze authority, GT score), plain-language red flags, and what the crowd thinks. |
| **Feel it** | Haptic heartbeat as a deadline closes in, a thud on payout, and a local notification when your market settles. |
| **Home-screen widget** | An Android widget shows the hottest live market: crowd odds, liquidity kept and when it closes. Tap it to jump straight into the market. |
| **Share-in** | Share a coin from Telegram, X or a browser (Share > Tailbet) and the checker opens with the address filled in. |
| **Autopsies** | Every settled market writes a one-line cause of death or survival. Share it. |
| **Seeker** | Shows your `.skr` name and a Seeker Genesis Token badge. |

## How CoinGecko API is used

CoinGecko is the engine, not decoration. Without it there are no markets, no odds context and no referee.

| Where | Endpoint |
|---|---|
| Discover candidate coins (newest pools with real liquidity) | `GET /onchain/pools/megafilter` (`networks=solana`, `sort=pool_created_at_desc`, `reserve_in_usd_min`) |
| Starting and final liquidity, price, 1h volume, buys/sells, price change, token image | `GET /onchain/networks/solana/pools/{address}` |
| Vitals on any coin: price, total liquidity, FDV, 24h volume | `GET /onchain/networks/solana/tokens/{address}` |
| Security and holders: GT score, holder count, top-10 share, mint and freeze authority | `GET /onchain/networks/solana/tokens/{address}/info` |
| Best pool for a token | `GET /onchain/networks/solana/tokens/{address}/pools` |

* **Creating markets:** `server/lib/engine.ts` (`createMarkets`)
* **Settling markets:** `server/lib/engine.ts` (`resolveDue`). A pool "survives" if `reserve_in_usd` is at least 50% of its starting value. If CoinGecko has no reading, the market is voided and everyone is refunded.
* **Attribution:** "Data by Coingecko API" appears on every screen that shows CoinGecko data, linking to coingecko.com/en/api.
* **No key in the APK.** The app only talks to our own backend (`server/`), which holds the key as an environment variable.

## How Solana Mobile is used

* **Mobile Wallet Adapter**: connect, then `signAndSendTransaction` for every bet (`mobile/src/features/tailbet/data-access/place-bet.ts`). Scaffolded from the official `expo-kit-wallet` template.
* **Payments**: stakes are SOL transfers into the escrow wallet; payouts are SOL transfers back out.
* **On-chain ledger**: a memo instruction in each bet (`tb1|b|<market>|<side>`) makes the bet self-describing. The backend has **no database**: it rebuilds all markets, bets and payouts from the escrow wallet's transaction history (`server/lib/ledger.ts`), so anyone can audit it on an explorer.
* **Seeker**: `.skr` primary-domain lookup and Seeker Genesis Token verification via the official `@solana-mobile/skr-domain` and `@solana-mobile/skr-genesis-token` packages.
* **Phone-only hardware**: camera QR scanning (`expo-camera`), haptics (`expo-haptics`), local notifications (`expo-notifications`), an Android home-screen widget (`react-native-android-widget`) and the Android share sheet (`expo-share-intent`).

## Architecture

```
Android app (Expo)  --HTTPS-->  Vercel serverless API (server/)  --->  CoinGecko Analyst API
      |                                  |
      | MWA sign + send                  | reads / writes (memo + transfers)
      v                                  v
                Solana devnet  <------  escrow wallet (server-held, devnet only)
```

State lives on chain. `GET /api/markets` nudges the engine (open new markets, settle due ones), and a scheduled GitHub
Actions ping (`.github/workflows/heartbeat.yml`) keeps it moving when nobody has the app open.

### Honest notes

* The widget refreshes whenever the app has fresh data and about every 30 minutes on its own (an Android limit), so it is a glanceable snapshot, not a live ticker.
* The escrow is **custodial** (a server-held devnet keypair). That is fine for play money; a mainnet version would need a trustless on-chain program and a legal review.
* Pools are pari-mutuel with 0.05 SOL of labelled house liquidity on each side so a market is never empty. A bet nobody matches still pays a multiplier against the house.
* Insiders can bet on coins they know will rug. That is part of how the odds become a signal; stakes are capped (0.01 to 0.5 SOL).
* Concentrated-liquidity pools can move liquidity without a rug, so the 50% rule is a simple, transparent proxy, and the rule is shown in the app.

## Run it yourself

### 1. Backend (`server/`)

```bash
cd server
npm install
npm run keygen          # prints a throwaway devnet escrow keypair
cp .env.example .env    # fill in the values below
npm test
```

| Variable | What |
|---|---|
| `COINGECKO_API_KEY` | Your CoinGecko Analyst key. Server-side only. |
| `ESCROW_SECRET_KEY` | The devnet keypair secret from `npm run keygen`. Fund its address with a few devnet SOL at https://faucet.solana.com |
| `SOLANA_RPC_URL` | Optional. A free devnet RPC URL (Helius, Alchemy) is more reliable than the public one. |
| `SYNC_SECRET` | Optional shared secret for the heartbeat endpoint. |

Deploy to Vercel: import the repo, set **Root Directory** to `server`, add the variables above. No build step is needed.

### 2. App (`mobile/`)

```bash
cd mobile
cp .env.example .env    # EXPO_PUBLIC_API_URL=https://<your-vercel-url>
npm install --legacy-peer-deps
npm run android         # needs the Android SDK, or just install the APK below
```

### 3. Install the APK

GitHub Actions builds an installable APK on every change: see **Releases > Tailbet APK (latest build)**
(`tailbet.apk`). Install it on a Seeker or any Android phone, or an emulator.

To test without a real wallet, install the **Fake Wallet** from the
[mobile-wallet-adapter releases](https://github.com/solana-mobile/mobile-wallet-adapter/releases), set the cluster to
Devnet, open Tailbet, tap **Connect Wallet**, then **Get play SOL**.

Set the `API_URL` repository variable (Settings > Secrets and variables > Actions > Variables) before the workflow runs.

## Repo layout

```
mobile/   Expo app (from the official expo-kit-wallet template)
server/   Vercel API: CoinGecko proxy, market engine, devnet escrow, ledger
.github/  APK build and heartbeat workflows
```

## Data and credits

Data by [Coingecko API](https://www.coingecko.com/en/api). Wallet, `.skr` and Seeker Genesis Token support by
[Solana Mobile](https://docs.solanamobile.com).
