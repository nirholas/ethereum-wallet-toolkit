# Offline build

Source for the single-file, air-gap-ready wallet page that bundles the official ethereumjs libraries with esbuild. Everything is inlined into one HTML file, so the result needs no network.

## What is in this directory

| File | Role |
|------|------|
| `src/wallet.js` | Browser wallet logic: keys, BIP39/BIP32, EIP-191, EIP-712, v3 keystores, legacy and EIP-1559 transactions. |
| `build.js` | esbuild bundle plus an HTML template (minified), writes `offline1.html` one directory up. |
| `build-simple.js` | Same bundle injected into `template.html` (not minified), writes `offline1.html` one directory up. |
| `template.html`, `test-wallet.js` | The page template and a Node smoke test of the wallet module. |
| `offline.html` | A previously built copy of the bundled page, committed for reference. A near-identical copy lives at the repository root as `offline-js-build.html`. |

The repository root also has `offline.html`, a separate single-file page that does not use this build.

## Libraries

`src/wallet.js` imports these packages, so a build needs them installed next to the scripts:

- `@ethereumjs/tx`, `@ethereumjs/common`, `@ethereumjs/rlp`, `@ethereumjs/util`
- `ethereum-cryptography` (secp256k1, keccak256, scrypt, random)
- `@scure/bip39`, `@scure/bip32`
- `esbuild` (build tool)

No `package.json` is checked in here, so there is no `npm run build` script yet: install those packages in this directory and run `node build.js`. That path has not been re-verified since the dependency manifest was removed.

## Offline behaviour

The committed pages contain no `fetch`, `XMLHttpRequest`, WebSocket, external script or external stylesheet, so they run from a file on an air-gapped machine. Transactions are signed locally from fields you type; nothing is broadcast.
