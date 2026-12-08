#!/bin/bash
# Run the eth_toolkit.py CLI test suites.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pytest test_cli.py test_vanity_workers.py "$@"
