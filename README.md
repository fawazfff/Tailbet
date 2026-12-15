<p align="center"><img src="docs/icon.png" width="120" alt="Tailbet app icon"></p>

# Tailbet

**Bet on whether a brand-new Solana coin survives the next 15 minutes. Hold it? Bet against it and you're hedged.**

Tailbet is a native Android app (Expo / React Native) for Seeker and any Android phone. Every few minutes it opens a
flash market on the freshest Solana pools, straight from CoinGecko: *"Will this coin keep at least 50% of its starting
liquidity by the deadline?"* You bet with devnet play money, the crowd's money becomes the odds, and CoinGecko's own
data settles the market and pays the winners automatically.

Built for the **Long Tail** hackathon (CoinGecko API x Superteam), Seeker Mobile Apps track. Everything in this repo was
built from 1 December 2026; it is a new project.

**▶ [Watch the 2-minute demo video](https://x.com/fawaztechyt_/status/2132081727245779170)** · Built by [@fawaztechyt_](https://x.com/fawaztechyt_)

> Devnet play money only. Nothing in Tailbet has real monetary value.

## How it works in 30 seconds

<table>
<tr>
<td width="300"><img src="docs/bet-flow.gif" width="280" alt="Placing a bet on $PRINTER, signing in Phantom, the market settling as rugged and the win being paid"></td>
<td>

1. **A new coin launches.** CoinGecko lists a fresh Solana pool with real liquidity, and Tailbet opens a 15-minute
   market on it: *will it keep at least half of its starting liquidity?*
2. **You pick a side.** **Survives** or **Rugs**, with a stake from 0.01 SOL. The app shows what you'd win before you
   confirm, and you sign one transaction with Mobile Wallet Adapter (Phantom, Solflare, Seeker) or the built-in play
   wallet.
3. **CoinGecko is the referee.** At the deadline the server reads the pool's liquidity from CoinGecko again. Below
   50% of the start means **Rugged**; otherwise **Survived**. No reading means everyone is refunded.
4. **Winners get paid automatically.** The payout is sent from the escrow wallet to your wallet. No claim button,
   and every step is a public devnet transaction.

*Why bet that a coin rugs?* If you hold it, a "Rugs" bet is cheap insurance. And the crowd's odds become a live rug
probability for every new coin.

</td>
</tr>
</table>

## For judges: try it in 2 minutes

| | |
|---|---|
| **1. Download the APK** | **[tailbet.apk](https://github.com/fawazfff/Tailbet/releases/download/apk-latest/tailbet.apk)** (about 43 MB: Seeker, any modern Android phone, or an Android emulator with the Fake Wallet). Allow "install unknown apps" if Android asks. |
| **2. Open it** | Welcome screen, then a 3-card intro. The app runs on **Solana devnet** with play money. |
| **3. Connect and sign with Mobile Wallet Adapter** | Tap **Connect Phantom, Solflare or Seeker**, approve, then open any live market, tap **Survives** or **Rugs**, **Confirm bet** and approve in your wallet. Using the Fake Wallet from the template? It works the same: switch it to devnet. |
| **No wallet handy?** | Tap **Play without a wallet**. The app makes a devnet play wallet on the phone and funds it, so you can bet in one tap. Same bet transaction, signed on-device. |
| **4. See CoinGecko at work** | Open a market: one-hour price chart, contract address, risk check, live liquidity kept. Markets settle by themselves 15 minutes after they open, 1 to 2 minutes after the deadline. |
| **5. Get paid** | Winners are paid automatically from the escrow wallet. Check **My bets** or the **Wallet** tab for the result, and tap **Share your win**. |
| **Backend** | https://tailbet.vercel.app (health: `/api/health`, markets: `/api/markets`). The CoinGecko key lives only on that server, never in the APK or this repo. |

Every market, bet and payout is a public devnet transaction from the escrow wallet
[`H1Gc7wdRa7yeWeSLpcjSZ6XpfTej3WMFY3QnyF2DsfpS`](https://explorer.solana.com/address/H1Gc7wdRa7yeWeSLpcjSZ6XpfTej3WMFY3QnyF2DsfpS?cluster=devnet),
so you can audit all of it on an explorer.

### Hackathon requirements, and where to find them

| Requirement | Where it is |
|---|---|
| Official Solana Mobile template | Scaffolded from `expo-kit-wallet`; the template's wallet code is kept in [`mobile/src/features/wallet/`](mobile/src/features/wallet) |
| Native Android app (not a web wrapper) | Expo / React Native, built to an APK by [`.github/workflows/android.yml`](.github/workflows/android.yml) |
| Connect and sign with Mobile Wallet Adapter | Connect on the welcome screen; every bet is signed in [`place-bet.ts`](mobile/src/features/tailbet/data-access/place-bet.ts) |
| CoinGecko API at the core | Creates, prices and settles every market: [`server/lib/coingecko.ts`](server/lib/coingecko.ts), [`server/lib/engine.ts`](server/lib/engine.ts). Endpoint list [below](#how-coingecko-api-is-used) |
| CoinGecko attribution | "Data by Coingecko API" on every screen with CoinGecko data, linking to coingecko.com/en/api |
| No API key in the APK or repo | The app only calls our backend; the key is a Vercel environment variable. See [`server/.env.example`](server/.env.example) and [`mobile/.env.example`](mobile/.env.example) |
| Deployed | Solana devnet, backend at https://tailbet.vercel.app |
| Installable APK | [tailbet.apk](https://github.com/fawazfff/Tailbet/releases/download/apk-latest/tailbet.apk) (phones and emulators) |
| Demo video (under 3 minutes) | [2:19 on X](https://x.com/fawaztechyt_/status/2132081727245779170) |
| Update: new features demo (about 100 s) | [On X](https://x.com/fawaztechyt_/status/2132754345707917697) |
| Built during the hackathon | New project, first commit 12 Dec 2026 |
| Seeker bonus | `.skr` name and Seeker Genesis Token badge for connected Seeker wallets ([`seeker-line.tsx`](mobile/src/features/play/seeker-line.tsx)); dApp Store listing ready in [`docs/DAPP_STORE.md`](docs/DAPP_STORE.md) |

<p align="center">
  <img src="docs/screenshots/markets.png" width="23%" alt="Live markets with chance of surviving, liquidity kept and payouts">
  <img src="docs/screenshots/settled.png" width="23%" alt="Settled markets with CoinGecko liquidity result">
  <img src="docs/screenshots/my-bets.png" width="23%" alt="My bets with wins and paid amounts">
  <img src="docs/screenshots/wallet.png" width="23%" alt="Profile with balance, profit and loss and history">
</p>

<p align="center">
  <img src="docs/screenshots/market-win.png" width="23%" alt="A won bet with the autopsy and the Share your win card">
</p>

*Markets (live odds and liquidity from CoinGecko), settled results, my bets with automatic payouts, and the profile with
profit and loss. Screenshots are from a real phone on devnet.*

## Why it exists

Most Solana memecoins die within hours, and nobody can see that coming from a price chart. The *crowd's money* is a
better rug signal than any single score, and betting that a coin rugs is also the cheapest insurance on a bag you hold.
So every fresh coin that CoinGecko lists gets a market, and the odds become a live "rug probability" you can read in a
second.

## What you can do

| | |
|---|---|
| **Play in one tap** | No wallet needed: tap *Play without a wallet* and the app makes a devnet play wallet on the phone and funds it. Or connect Phantom, Solflare or Seeker through Mobile Wallet Adapter. |
| **Markets** | 15-minute flash markets auto-created from CoinGecko's newest Solana pools with real liquidity. Live liquidity kept, crowd odds, payouts, countdown and a coin picture or generated avatar on every card. Star a coin to watch it. |
| **Coin page** | One-hour price chart, contract address (copy, GeckoTerminal, Solscan), and a plain-words **risk check** from CoinGecko token data (top-10 holders, mint and freeze authority, liquidity, GT score). |
| **Bet** | Pick a stake, tap *Survives* or *Rugs*, confirm. One transaction moves your stake to escrow and records the bet on-chain. |
| **Settle and get paid** | After the deadline the server reads CoinGecko again, decides the outcome, and pays winners from escrow automatically. Every market, bet and payout is a public devnet transaction. |
| **Rug radar** | A card on Markets: how many new coins settled in the last 24 hours, how many rugged, and how often the odds called it right. Computed from the on-chain results (`radar` in `server/lib/views.ts`). |
| **Profile** | Avatar, username, balance, profit and loss, win rate, what you are waiting on, bet history and a live leaderboard. Shows your `.skr` name and Seeker Genesis badge. |
| **Weekly seasons** | The leaderboard starts fresh every Monday 00:00 UTC (switch to *All time* any time), so a newcomer can top the board. |
| **Research streak** | Days in a row you looked into at least 3 coins (opening a market or using *Check a coin*). It rewards research, not betting. |
| **Play limits** | Your own daily bet limit (checked before the confirm sheet) and a break reminder after 15, 30 or 60 minutes. Settings, stored on the phone. |
| **Alerts** | A notification with the amount when your bet settles, and a warning when a coin you starred starts dumping. |
| **Share a win** | One tap makes a picture of your win (with "Data by Coingecko API") for X or anywhere. |
| **Check a coin** | Paste an address, scan a QR code, or share a coin from X or Telegram into Tailbet. |
| **Feel it** | Haptic heartbeat as a deadline closes in, springy glass-style UI that follows the phone's dark or light setting. |

## How CoinGecko API is used

CoinGecko is the engine, not decoration. Without it there are no markets, no odds context and no referee.

| Where | Endpoint |
|---|---|
| Discover candidate coins (newest pools with real liquidity) | `GET /onchain/pools/megafilter` (`networks=solana`, `sort=pool_created_at_desc`, `reserve_in_usd_min`) |
| Starting and final liquidity, price, 1h volume, buys/sells, price change, token image | `GET /onchain/networks/solana/pools/{address}` |
| Vitals on any coin: price, total liquidity, FDV, 24h volume | `GET /onchain/networks/solana/tokens/{address}` |
| Security and holders: GT score, holder count, top-10 share, mint and freeze authority | `GET /onchain/networks/solana/tokens/{address}/info` |
| Best pool for a token | `GET /onchain/networks/solana/tokens/{address}/pools` |
| One-hour price chart | `GET /onchain/networks/solana/pools/{address}/ohlcv/minute` |

* **Creating markets:** `server/lib/engine.ts` (`createMarkets`)
* **Settling markets:** `server/lib/engine.ts` (`resolveDue`). A pool "survives" if `reserve_in_usd` is at least 50% of its starting value. If CoinGecko has no reading, the market is voided and everyone is refunded.
* **Attribution:** "Data by Coingecko API" appears on every screen that shows CoinGecko data, linking to coingecko.com/en/api.
* **No key in the APK.** The app only talks to our own backend (`server/`), which holds the key as an environment variable.

## How Solana Mobile is used

* **Mobile Wallet Adapter**: connect, then `signAndSendTransaction` for every bet (`mobile/src/features/tailbet/data-access/place-bet.ts`). Scaffolded from the official `expo-kit-wallet` template.
* **Payments**: stakes are SOL transfers into the escrow wallet; payouts are SOL transfers back out.
* **On-chain ledger**: a memo instruction in each bet (`tb1|b|<market>|<side>`) makes the bet self-describing. The backend has **no database**: it rebuilds all markets, bets and payouts from the escrow wallet's transaction history (`server/lib/ledger.ts`), so anyone can audit it on an explorer.
* **Seeker**: when you connect a Seeker wallet, the Wallet tab shows your `.skr` name (your primary name, or the first `.skr` name you own, since most owners never pick a primary) and a Seeker Genesis holder badge, read from mainnet with the official `@solana-mobile/skr-domain` and `@solana-mobile/skr-genesis-token` packages (`mobile/src/features/play/seeker-line.tsx`).
* **Phone-only hardware**: camera QR scanning (`expo-camera`), haptics (`expo-haptics`), local notifications (`expo-notifications`) and the Android share sheet (`expo-share-intent`).

## Architecture

```
Android app (Expo)  --HTTPS-->  Vercel serverless API (server/)  --->  CoinGecko Analyst API
      |                                  |
      | MWA sign + send                  | reads / writes (memo + transfers)
      v                                  v
                Solana devnet  <------  escrow wallet (server-held, devnet only)
```

State lives on chain. `GET /api/markets` nudges the engine (open new markets, settle due ones), and a scheduled GitHub
Actions job (`.github/workflows/heartbeat.yml`) pings it every 3 minutes so markets keep opening and settling when nobody has the app open.

### Honest notes

* The escrow is **custodial** (a server-held devnet keypair). That is fine for play money; a mainnet version would need a trustless on-chain program and a legal review.
* Pools are pari-mutuel with 0.05 SOL of labelled house liquidity on each side so a market is never empty. A bet nobody matches still pays a multiplier against the house.
* Insiders can bet on coins they know will rug. That is part of how the odds become a signal; stakes are capped (0.01 to 0.5 SOL).
* No dark patterns. There are no near-miss effects, loss-chasing prompts or random bonus rewards, and the only streak counts coins you researched. Player-set daily limits and break reminders ship in the app.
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
`npm run smoke` runs a full market, bet, settle and payout cycle on devnet.

### 2. App (`mobile/`)

```bash
cd mobile
cp .env.example .env    # EXPO_PUBLIC_API_URL=https://<your-vercel-url>
npm install --legacy-peer-deps
npm run android         # needs the Android SDK, or just install the APK below
```

### 3. Install the APK

GitHub Actions builds an installable APK on every app change: see **Releases > Tailbet APK (latest build)**
(`tailbet.apk`). Install it on a Seeker or any Android phone, or an emulator.

To test without a real wallet, install the **Fake Wallet** from the
[mobile-wallet-adapter releases](https://github.com/solana-mobile/mobile-wallet-adapter/releases) and set its cluster to
Devnet. Open Tailbet, tap **Connect Phantom, Solflare or Seeker** and approve in the Fake Wallet. Then open the
**Wallet** tab and tap **Get free SOL** (if the house is busy it opens the public Solana faucet) for free play SOL, and place a bet from any live market.

## Repo layout

```
mobile/   Expo app (from the official expo-kit-wallet template)
server/   Vercel API: CoinGecko proxy, market engine, devnet escrow, ledger
.github/  APK build and heartbeat workflows
```

## Data and credits

Data by [Coingecko API](https://www.coingecko.com/en/api). Wallet, `.skr` and Seeker Genesis Token support by
[Solana Mobile](https://docs.solanamobile.com).

## Roadmap

* **dApp Store**: submission checklist and listing copy are in [`docs/DAPP_STORE.md`](docs/DAPP_STORE.md). The APK still needs a stable release signing key.
* **Push notifications**: results and drop alerts are local notifications today (they fire while the app runs). Server push needs a Firebase project.
* **Mainnet**: needs a trustless on-chain escrow program instead of the custodial devnet escrow.
