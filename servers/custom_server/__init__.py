"""
MCP Custom Server
Servidor MCP personalizado con funcionalidades de análisis de texto,
procesamiento de datos y cálculos estadísticos.
"""

from .server import serve

def main():
    """Función principal del servidor MCP personalizado"""
    import argparse
    import asyncio
    import logging
    import sys

    parser = argparse.ArgumentParser(
        description="Servidor MCP personalizado para análisis y procesamiento"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Habilitar logging detallado"
    )

    args = parser.parse_args()
    
    # Configurar logging
    logging_level = logging.INFO if args.verbose else logging.WARNING
    logging.basicConfig(level=logging_level, stream=sys.stderr)
    
    # Ejecutar servidor
    asyncio.run(serve())

if __name__ == "__main__":
    main()
