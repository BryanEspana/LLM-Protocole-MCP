"""
MCP Git Server
A Python implementation of the MCP Git Server for Git operations.
"""

from .server import serve


def main():
    """MCP Git Server - Git operations for MCP"""
    import click
    from pathlib import Path
    import logging
    import sys
    import asyncio

    @click.command()
    @click.option("--repository", "-r", type=Path, help="Git repository path")
    @click.option("-v", "--verbose", count=True)
    def cli(repository: Path | None, verbose: int) -> None:
        """MCP Git Server - Git functionality for MCP"""
        
        logging_level = logging.WARN
        if verbose == 1:
            logging_level = logging.INFO
        elif verbose >= 2:
            logging_level = logging.DEBUG

        logging.basicConfig(level=logging_level, stream=sys.stderr)
        asyncio.run(serve(repository))

    cli()


if __name__ == "__main__":
    main()
