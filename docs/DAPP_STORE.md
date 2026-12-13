# Solana dApp Store checklist

Tailbet is close to submittable. What is done and what is left.

## Done

* Native Android app (Expo / React Native), package `com.tailbet.app`
* Mobile Wallet Adapter connect and sign, Seeker `.skr` name and Genesis badge
* Public repo with MIT license, installable APK on every push
* App icon, screenshots in `docs/screenshots/`, privacy-friendly (no accounts, no tracking, no key in the app)

## Left to do

1. **Stable release key (wired up).** CI signs the release APK with our own key when these GitHub Actions secrets exist: `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` (see `.github/scripts/sign_release.py`). Without them it falls back to the debug key. Keep a private backup of the keystore: the dApp Store ties updates to it, so never lose it, and never commit it.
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
