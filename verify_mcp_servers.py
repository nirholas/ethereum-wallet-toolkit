#!/usr/bin/env python3
"""
Comprehensive verification script for all 5 MCP servers.
Tests with REAL Ethereum data to prove implementations work.

This script can be run with: python3 verify_mcp_servers.py

It runs the same checks as verify_all_servers.py, so the two entry points
can never drift apart again.
"""

import os
import runpy

runpy.run_path(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify_all_servers.py'),
    run_name='__main__',
)
