# Superteam Earn submission: draft answers

Listing: Long Tail: Seeker Mobile Apps with Coingecko Data. Deadline: 15 Dec 2026, 23:59 UTC.

Fill the bracketed parts, then paste each answer into the matching field.

**Public GitHub repository**
https://github.com/fawazfff/Tailbet

**Link to your installable APK**
https://github.com/fawazfff/Tailbet/releases/download/apk-latest/tailbet.apk
(Check the release exists and that you set the `API_URL` variable before the last build.)

**Demo video (up to 3 minutes, viewable by anyone with the link)**
https://x.com/fawaztechyt_/status/2132081727245779170

**Project name and one-line pitch**
Tailbet: bet on whether a brand-new Solana coin survives the hour, and hedge your bag by betting it rugs.

**What role does Coingecko API play in your project?**
CoinGecko is the engine and the referee. The megafilter endpoint finds the newest Solana pools with real
liquidity and each becomes a flash market. Pool, token and token-info endpoints give live liquidity retention,
volume, buys vs sells, holders, top-10 share, mint and freeze authority and GT score, shown on every market and in the
coin checker. At each deadline the server re-reads the pool from CoinGecko, decides whether it kept at least 50% of its
starting liquidity, and pays winners automatically. Without CoinGecko there are no markets, no context and no
settlement. The API key lives only on our backend, never in the APK, and "Data by Coingecko API" is shown wherever the
data appears.

**How does your app use Solana (Mobile Wallet Adapter or Seeker Connect)?**
Every bet is one transaction signed through Mobile Wallet Adapter: a SOL transfer into escrow plus a memo that records the
market and side. Payouts are SOL transfers back to winners. The backend has no database: it rebuilds all markets, bets
and payouts from the escrow wallet's on-chain history, so the ledger is auditable on any explorer. The app also reads
the player's `.skr` name and Seeker Genesis Token. Phone-only features: camera QR scanning, haptics, local
notifications, image sharing and the Android share sheet. Runs on devnet with play money.

**Team members' X handles**
@fawaztechyt_

**Any feedback on building with Coingecko API? (optional)**
The megafilter endpoint made "newest pools with real liquidity" a single call, which is what the whole product is built
on. Brand-new pools return null liquidity for the first minutes and sparse token info, so we filter on a minimum
liquidity and treat missing data as "void and refund" instead of guessing. Node's fetch needs proxy settings in some
sandboxes, which cost us time.

## Demo video outline (3 minutes)

1. 0:00 Open the app: tap Play instantly, show the live market list. "A bet on whether a new coin survives the hour."
2. 0:20 Wallet tab: show the play wallet, balance and profile. Mention you can also connect Phantom or Seeker.
3. 0:45 Open a market: price chart, contract address, risk check, liquidity kept. All CoinGecko data.
4. 1:15 Place a bet: confirm sheet, success haptic, receipt that says Waiting.
5. 1:40 Share a coin from Telegram or X into Tailbet, or scan a QR code: vitals, red flags, crowd odds.
6. 2:10 A settled market: result notification with the amount, autopsy, "View on-chain", and tap Share your win.
7. 2:40 Profile: profit and loss, leaderboard, Seeker badge. Close on "Data by Coingecko API".

Tip: for step 6, settle a 15-minute market in advance, or use the "Just settled" list. Do not stage or fake a result.

## Build in public

Post progress on X and tag @solanamobile, @coingecko_api and @superteam.

Launch post with the demo video: https://x.com/fawaztechyt_/status/2132081727245779170
