# Web: browser vanity generators

Live at **https://ethereum-wallet-toolkit.nirholas.workers.dev** (mirror: https://nirholas.github.io/ethereum-wallet-toolkit/).

Two static pages that run entirely in the browser. No server, no analytics, no network calls; private keys never leave the tab.

| Page | What it does |
| --- | --- |
| `index.html` | **EVM vanity wallet.** Grinds secp256k1 keypairs across Web Workers until the address matches your hex prefix and/or suffix (optionally EIP-55 case-sensitive). Every match is re-derived and verified before it is shown. Export as a password-encrypted keystore V3 (scrypt + AES-128-CTR, importable into MetaMask, Geth, Foundry) or as a raw private key. |
| `create2.html` | **CREATE2 vanity salt.** Searches salts for a given deployer/factory and `keccak256(initCode)` so the deployed contract lands on a vanity address. Presets for the Arachnid deterministic-deployment proxy, CreateX, Safe v1.4.1 and the Coinbase Smart Wallet factory. No keys involved. |

Crypto is [`@noble/curves`](https://github.com/paulmillr/noble-curves) and [`@noble/hashes`](https://github.com/paulmillr/noble-hashes); `ethers` is lazy-loaded only when you export a keystore.

## Develop

```bash
cd web
npm install
npm run dev      # http://localhost:5173
npm test         # 52 tests: derivation vs ethers, validation, workers, wordlist
npm run build    # static site in web/dist, with ../docs published at /docs/
```

Deploying (Cloudflare Workers and GitHub Pages): see [docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md).

## Layout

```
web/
  index.html, create2.html     pages
  src/eth/vanity/
    eoa-grinder.js             EOA grind orchestrator (worker pool, pause/stop, progress)
    eoa-grinder-worker.js      secp256k1 point-add + keccak hot loop
    grinder.js                 CREATE2 grind orchestrator
    grinder-worker.js          CREATE2 salt hot loop
    validation.js              pattern/address/initcode checks, EIP-55, difficulty estimates
    wordlist.js                hex-spellable presets and leetspeak helpers
    chains.js                  chain metadata for CREATE2 factories
  tests/                       vitest suites
```
