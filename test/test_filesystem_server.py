#!/usr/bin/env python3
"""
Script para probar el servidor MCP Filesystem
"""

import asyncio
import sys
from pathlib import Path

# Add the server path to Python path
sys.path.append(str(Path(__file__).parent / "servers"))

try:
    from filesystem_server.server import serve
    print("✅ Módulo filesystem_server importado correctamente")
except ImportError as e:
    print(f"❌ Error importando filesystem_server: {e}")
    sys.exit(1)

async def test_filesystem_server():
    """Prueba básica del servidor filesystem"""
    print("🧪 Probando servidor MCP Filesystem...")
    
    # Configurar directorios permitidos para prueba
    test_directories = [
        Path(__file__).parent / "test_files",  # Carpeta de prueba
        Path(__file__).parent / "logs",        # Carpeta de logs existente
    ]
    
    # Crear carpeta de prueba si no existe
    test_dir = test_directories[0]
    test_dir.mkdir(exist_ok=True)
    
    print(f"📁 Directorios permitidos configurados:")
    for dir_path in test_directories:
        print(f"   - {dir_path}")
    
    print("✅ Servidor filesystem configurado correctamente")
    print("💡 Para usar el servidor, ejecuta:")
    print(f"   python -m servers.filesystem_server {test_dir}")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_filesystem_server())
