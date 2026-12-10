# ethereum-wallet-toolkit: agent guide

Python CLI and five MCP servers for Ethereum wallets (keys, HD wallets, v3 keystores, EIP-191/EIP-712/transaction signing, vanity addresses), plus a Vite web app (`web/`) with browser vanity-wallet and CREATE2 generators. Full overview: [README.md](README.md).

## Layout

- `eth_toolkit.py`: single-file CLI (`generate`, `restore`, `derive`, `vanity`, `sign`, `verify`, `validate`, `keystore`, `transaction`, `typed-data`). Small standalone CLIs sit beside it (`wallet.py`, `keystore.py`, `sign.py`, `transaction.py`, `typed_data.py`, `validate.py`, `vanity.py`).
- `ethereum-wallet-mcp/`, `keystore-mcp-server/`, `signing-mcp-server/`, `transaction-mcp-server/`, `validation-mcp-server/`: stdio MCP servers, each its own Python package (`src/`, `tests/`, `pyproject.toml`, Python 3.11 or newer).
- `web/`: static site (`index.html`, `create2.html`, `src/eth/vanity/`, `tests/`). `docs/` is copied to `/docs/` at build time.
- `offline.html`, `offline-js-build.html`, `offline-build/`: single-file offline wallet pages and their build scripts.
- `x402-facilitator/`: separate TypeScript service (Node 22.20+ or 24.5+).
- `plugins/`, `.claude-plugin/`: Claude Code plugin marketplace.

## Commands

```bash
pip install -r requirements.txt     # CLI dependency (eth-account)
./run_tests.sh                      # root CLI tests: test_cli.py, test_vanity_workers.py
./run_all_tests.sh                  # installs and tests the five MCP servers
pytest keystore-mcp-server/tests -v # one server (install it first: pip install -e ./keystore-mcp-server)

cd web && npm ci
npm test                            # vitest
npm run build                       # vite build, then copies ../docs and the llms files to dist/

cd offline-build && npm ci          # pinned esbuild and ethereumjs libraries
npm test                            # node smoke test of src/wallet.js
npm run build                       # writes ../offline1.html (a build artifact, gitignored)
```

Deploys are manual (GitHub Actions is not used): see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Rules for changes

- This is key-handling code. Never generate, print, log or commit a real private key or seed phrase; use the test vectors already in the tests.
- The web pages must stay network-free. Keep the `<meta http-equiv="Content-Security-Policy">` on `web/index.html` and `web/create2.html` strict (`script-src 'self'`, `connect-src 'self'`), and add no third-party script, font or analytics.
- Files that hold keys or keystores are written owner-only through `write_private_file` in `eth_toolkit.py`.
- Each MCP server keeps its tool logic in pure `*_impl()` functions with a thin registered wrapper; add tests beside the existing ones.
- The README tool counts come from the `@server.tool` registrations; update them when a tool is added or removed.
- The LICENSE is all rights reserved. Do not describe the project as MIT or open source.
- Follow the existing code style and update the docs when behavior changes. See [CONTRIBUTING.md](CONTRIBUTING.md).
