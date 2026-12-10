# Getting started with ethereum-wallet-toolkit

A collection of Ethereum wallet tools: Python CLI utilities (`eth_toolkit.py`, `wallet.py`, `keystore.py`, `sign.py`, `transaction.py`, `typed_data.py`, `validate.py`, `vanity.py`), five Model Context Protocol (MCP) servers exposing wallet functionality to AI assistants, a fully offline single-file HTML wallet (`offlin

## Install

CLI (Python 3.11 or newer recommended):

```bash
git clone https://github.com/nirholas/ethereum-wallet-toolkit.git
cd ethereum-wallet-toolkit
pip install -r requirements.txt
```

MCP server (Python 3.11 or newer), straight from PyPI:

```bash
uvx ethereum-wallet-mcp
```

## First commands

```bash
python eth_toolkit.py generate                          # random wallet
python eth_toolkit.py generate --mnemonic --words 24    # BIP39 wallet
python eth_toolkit.py vanity --prefix dead --threads 4  # vanity address
python eth_toolkit.py sign --key 0x... --message "Hello"
```

## Run the tests

```bash
./run_tests.sh        # CLI suites (test_cli.py, test_vanity_workers.py)
./run_all_tests.sh    # the five MCP servers
```

## Next steps

- [Examples](./examples.md) shows runnable snippets.
- The [README](https://github.com/nirholas/ethereum-wallet-toolkit#readme) is the complete reference.
- Found a problem? [Open an issue](https://github.com/nirholas/ethereum-wallet-toolkit/issues).
