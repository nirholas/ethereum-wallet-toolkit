# Security Policy

## Overview

ethereum-wallet-toolkit: Python toolkit for Ethereum wallets: CLI tools + Model Context Protocol (MCP) servers for wallet generation, BIP39/BIP44 HD wallets, Web3 Secret Storage V3 keystores, and EIP-712 typed data signing

## Reporting a Vulnerability

If you discover a security issue, please report it responsibly:

1. **Do NOT** open a public issue
2. Email the maintainer or open a private security advisory on GitHub
3. Include steps to reproduce the vulnerability
4. Allow reasonable time for a fix before disclosure

## Supported Versions

| Version | Supported |
|---------|-----------|
| latest  | ✅        |

<!-- pq-crypto:start -->
## Cryptography and post-quantum readiness

Reviewed 2026-12-10 against NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA), NIST IR 8547 and NSA CNSA 2.0.

| Area | What this repository uses | Quantum status |
|---|---|---|
| Transport (Node.js) | TLS comes from the OpenSSL bundled with Node. Run it on Node 24 LTS, or Node 22.20 or later. | Node 22.20+ and 24.5+ bundle OpenSSL 3.5, which offers the hybrid X25519MLKEM768 key exchange (X25519 plus ML-KEM-768, FIPS 203) by default. Node 18 and 20 are end of life and bundle OpenSSL 3.0, which cannot negotiate it. |
| Transport (Python) | Python's `ssl` module uses the OpenSSL it was built against. | X25519MLKEM768 needs OpenSSL 3.5 or later: Debian trixie (the current `python:*-slim` base) or Alpine 3.22+. Bookworm-based images ship OpenSSL 3.0 and cannot negotiate it. |
| Key generation | Python tools: `eth-account` (`os.urandom`) and `secrets.token_hex(32)`. Browser tools: `crypto.getRandomValues`, with a fresh 32-byte CSPRNG nonce for every ECDSA signature. | 256-bit keys from the operating system CSPRNG. No `random` or `Math.random` is used for keys, salts, IVs or nonces. |
| Secret files | Wallet JSON, vanity results and keystores written with `--output`, and the keystore MCP server's files, are created with mode 0600 (owner only), and an existing file is tightened. Private keys are printed only when you ask for a wallet or a decrypted key. | Local hygiene, not a quantum matter. |
| Keystore encryption | Web3 Secret Storage v3: scrypt (N=262144, r=8, p=1) or PBKDF2-HMAC-SHA256, then AES-128-CTR with a Keccak-256 MAC. The offline browser page uses PBKDF2-HMAC-SHA256 with 262144 iterations. | The cipher and MAC are fixed by the v3 format that geth, MetaMask and `eth-account` all read, so they cannot change without breaking every wallet. AES-128 keeps about 64 bits of security against Grover search, so the password and the scrypt cost carry the protection: use a long random passphrase and keep keystores offline. |
| Signatures | EIP-191 and EIP-712 messages and transactions are verified against the signer's Ethereum address (secp256k1 recovery). There is no signature scheme of this repository's own. | Verification of Ethereum signatures only, so there is no ML-DSA co-signature to add. |
| EVM keys | EVM accounts and transactions are signed with secp256k1 ECDSA. | Quantum-vulnerable, on the same IR 8547 dates as ECDSA. Only an Ethereum protocol change (for example account abstraction with a post-quantum verifier) can move account keys. |

Dates that apply: NIST IR 8547 (final, October 2026) deprecates quantum-vulnerable signatures and key establishment (RSA, ECDSA, EdDSA, ECDH) after 2030 and disallows them after 2035, and disallows 112-bit symmetric ciphers in 2030. CNSA 2.0 requires quantum-resistant algorithms in new US National Security System acquisitions from 2027-01-01. AES-256 and SHA-256 or stronger keep their security margin against quantum search.

Report a weakness in this section the same way as any other vulnerability. To re-run the scan: `node scripts/pq-scan.mjs <path-to-this-repo>` from [nirholas/three.ws](https://github.com/nirholas/three.ws).
<!-- pq-crypto:end -->
