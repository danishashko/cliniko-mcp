"""cliniko-mcp: an unofficial MCP server for the Cliniko practice management API. Not affiliated with Cliniko."""

from .server import INSTRUCTIONS, __version__, build_server, main

__all__ = ["INSTRUCTIONS", "__version__", "build_server", "main"]
