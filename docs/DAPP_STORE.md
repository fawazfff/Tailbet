# Solana dApp Store checklist

Tailbet is close to submittable. What is done and what is left.

## Done

* Native Android app (Expo / React Native), package `com.tailbet.app`
* Mobile Wallet Adapter connect and sign, Seeker `.skr` name and Genesis badge
* Public repo with MIT license, installable APK on every push
* App icon, screenshots in `docs/screenshots/`, privacy-friendly (no accounts, no tracking, no key in the app)

## Left to do

1. **Stable release key.** Generate a keystore once (`keytool -genkey -v -keystore tailbet-release.jks -alias tailbet -keyalg RSA -keysize 2048 -validity 10000`), keep it private, add it as GitHub Actions secrets, and sign the release build with it. The dApp Store ties updates to this key, so never lose it.
2. **Version code.** Set `expo.android.versionCode` and bump it for every store release.
3. **Publisher and app NFTs** with the Solana dApp Store CLI (`npx @solana-mobile/dapp-store-cli`), then `config.yaml` below.
4. **Listing assets**: 512x512 icon (`mobile/assets/images/icon.png` is 1024x1024), a 1200x600 banner and 4 phone screenshots.

## Listing copy

* **Name:** Tailbet
* **Short description:** Bet on whether a brand-new Solana coin survives the hour. Bet it rugs to hedge your bag.
* **Long description:** Every few minutes Tailbet opens a flash market on the freshest Solana coins from CoinGecko: will it keep at least half of its starting liquidity by the deadline? Back Survives or Rugs with devnet play money, watch the live odds, one-hour chart and risk check, and get paid automatically when CoinGecko settles the market. Check any coin by scanning a QR code or sharing it from X or Telegram. Data by Coingecko API.
* **Category:** Finance / Games
* **Website:** https://tailbet.vercel.app
* **Source:** https://github.com/fawazfff/Tailbet

## config.yaml (fill in after the publisher NFT exists)

```yaml
publisher:
  name: Tailbet
  website: https://tailbet.vercel.app
  email: <contact email>
app:
  name: Tailbet
  android_package: com.tailbet.app
release:
  catalog:
    en-US:
      name: Tailbet
      short_description: Bet on whether a new Solana coin survives the hour.
```
