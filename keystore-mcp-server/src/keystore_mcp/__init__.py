"""
Keystore MCP Server

MCP server for Ethereum keystore encryption, decryption, and management.
"""

__version__ = "1.0.0"

from .server import create_server, main

__all__ = ["main", "create_server", "__version__"]
