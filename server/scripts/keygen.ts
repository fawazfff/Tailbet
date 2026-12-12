// Generates a throwaway DEVNET escrow keypair. Put the secret in Vercel as ESCROW_SECRET_KEY.
import { Keypair } from '@solana/web3.js'
import bs58 from 'bs58'

const kp = Keypair.generate()
console.log('Public address (fund this with devnet SOL at https://faucet.solana.com):')
console.log(kp.publicKey.toBase58())
console.log('\nESCROW_SECRET_KEY (keep private, devnet only):')
console.log(bs58.encode(kp.secretKey))
