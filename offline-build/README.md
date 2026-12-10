# Offline build

Source for the single-file, air-gap-ready wallet page that bundles the official ethereumjs libraries with esbuild. Everything is inlined into one HTML file, so the result needs no network.

## Build and test

Requires Node.js 18 or newer (checked with Node 24). From this directory:

```bash
npm ci               # installs the pinned libraries and esbuild from package-lock.json
npm run build        # build.js: minified bundle, writes ../offline1.html
npm run build:simple # build-simple.js: unminified bundle injected into template.html, writes ../offline1.html
npm test             # test-wallet.js: Node smoke test of src/wallet.js (28 checks)
```

Both build scripts write `offline1.html` one directory up (the repository root). It is a build artifact, so move or delete it when you are done; the committed pages are `offline.html` here and `offline-js-build.html` at the root.

## What is in this directory

| File | Role |
|------|------|
| `src/wallet.js` | Browser wallet logic: keys, BIP39/BIP32, EIP-191, EIP-712, v3 keystores, legacy and EIP-1559 transactions. |
| `build.js` | esbuild bundle plus an inline HTML template (minified), writes `../offline1.html`. |
| `build-simple.js` | Same bundle injected into `template.html` (not minified), writes `../offline1.html`. |
| `template.html`, `test-wallet.js` | The page template and a Node smoke test of the wallet module. |
| `package.json`, `package-lock.json` | Exact dependency versions. |
| `offline.html` | A previously built copy of the bundled page, committed for reference. A near-identical copy lives at the repository root as `offline-js-build.html`. |

The repository root also has `offline.html`, a separate single-file page that does not use this build.

## Libraries

`package.json` pins exact versions:

- `@ethereumjs/tx` 5.4.0, `@ethereumjs/common` 4.4.0, `@ethereumjs/util` 9.1.0, `@ethereumjs/rlp` 5.0.2
- `ethereum-cryptography` 2.2.1 (secp256k1, keccak256, scrypt, random)
- `@scure/bip39` 1.6.0, `@scure/bip32` 1.7.0
- `events` 3.3.0, which the ethereumjs packages import and the browser does not provide
- `@noble/hashes` 1.8.0, listed so one copy is shared by the bundle (`@noble/curves` 1.9.x pins exactly that version)
- `esbuild` 0.27.2 (build tool)

These are the versions whose bundled library code matches the committed `offline.html` line for line (checked by rebuilding and diffing). The page template and `src/wallet.js` have changed since that file was built, so a fresh build differs from it only in that application code.

## Offline behaviour

Pages produced by both build scripts (checked by grepping the output) and the committed pages contain no `fetch`, `XMLHttpRequest`, WebSocket, external script or external stylesheet, so they run from a file on an air-gapped machine. The only URLs in them are inside library comments and data, plus one `<a href>` to this repository that makes a request only if you click it. Transactions are signed locally from fields you type; nothing is broadcast.
