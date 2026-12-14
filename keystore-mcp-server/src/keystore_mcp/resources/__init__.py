"""Resources package for Keystore MCP Server."""

from .examples import register_example_resources
from .security import register_security_resources
from .specification import register_specification_resources

__all__ = [
    "register_specification_resources",
    "register_security_resources",
    "register_example_resources",
]
