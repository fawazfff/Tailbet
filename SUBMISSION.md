# Tailbet: Long Tail hackathon submission

Track: Long Tail: Seeker Mobile Apps with Coingecko Data.

| | |
|---|---|
| Demo video | https://x.com/fawaztechyt_/status/2132081727245779170 |
| Update: new features demo | https://x.com/fawaztechyt_/status/2132754345707917697 |
| Public repo | https://github.com/fawazfff/Tailbet |
| Installable APK | https://github.com/fawazfff/Tailbet/releases/download/apk-latest/tailbet.apk |
| Backend | https://tailbet.vercel.app |
| Escrow wallet (every market, bet and payout on-chain) | [H1Gc7wdRa7yeWeSLpcjSZ6XpfTej3WMFY3QnyF2DsfpS](https://explorer.solana.com/address/H1Gc7wdRa7yeWeSLpcjSZ6XpfTej3WMFY3QnyF2DsfpS?cluster=devnet) |
| Team | [@fawaztechyt_](https://x.com/fawaztechyt_) |

## One-line pitch

Tailbet: 15-minute prediction markets on brand-new Solana coins. Bet on whether a coin keeps half its liquidity, or
hedge your bag by betting it rugs. CoinGecko data opens, prices and settles every market, and winners are paid
automatically.

## What role does Coingecko API play?

CoinGecko is the engine and the referee. The onchain megafilter endpoint finds the newest Solana pools with real
liquidity, and each one becomes a flash market. Pool and token endpoints give live liquidity kept, volume, buys vs
sells, price change and token images on every market card. Token info (GT score, holders, top-10 share, mint and freeze
authority) powers a plain-language risk check, and minute OHLCV draws the one-hour price chart. At each deadline the
server re-reads the pool from CoinGecko, decides whether it kept at least 50% of its starting liquidity, and pays
winners automatically. Without CoinGecko there are no markets, no context and no settlement. The API key lives only on
our backend, never in the APK or repo, and "Data by Coingecko API" is shown wherever the data appears.

## How does the app use Solana?

Every bet is one transaction signed through Mobile Wallet Adapter (Phantom, Solflare or Seeker): a SOL transfer into an
escrow wallet plus a memo that records the market and side. Payouts are SOL transfers back to winners, sent
automatically. The backend has no database: it rebuilds every market, bet and payout from the escrow wallet's devnet
history, so the whole ledger is auditable on any explorer. A connected Seeker wallet shows its `.skr` name and a Seeker
Genesis holder badge. "Play without a wallet" creates an on-device devnet wallet for people without one, using the same bet
transaction. Phone-only features: QR scanning with the camera, share a coin into Tailbet from any app, win/loss and
"starred coin is dumping" notifications, haptics, and a shareable win card. Runs on devnet with play money.

## Feedback on building with Coingecko API

The megafilter endpoint made "newest pools with real liquidity" a single call, which the whole product is built on.
Minute OHLCV made the in-app price chart easy. Brand-new pools return null liquidity for the first minutes and sparse
token info, so we filter on a minimum liquidity and treat missing data as "void and refund" instead of guessing. More
docs examples for brand-new pools would help.

## Try it in 2 minutes

Install the APK, connect a wallet or tap **Play without a wallet** (or connect Phantom, Solflare, Seeker or the Fake Wallet on devnet), open a live
market, bet **Survives** or **Rugs**, and the market settles itself about 15 minutes later with an automatic payout.
