"""
MCP Filesystem Server
A Python implementation of the MCP Filesystem Server for file operations.
"""

from .server import serve


def main():
    """MCP Filesystem Server - File operations for MCP"""
    import argparse
    import asyncio
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="MCP server for filesystem operations"
    )
    parser.add_argument(
        "directories",
        nargs="*",
        type=Path,
        help="Allowed directories for filesystem operations"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()
    
    # Setup logging
    import logging
    import sys
    
    logging_level = logging.INFO if args.verbose else logging.WARNING
    logging.basicConfig(level=logging_level, stream=sys.stderr)
    
    asyncio.run(serve(args.directories))


if __name__ == "__main__":
    main()
