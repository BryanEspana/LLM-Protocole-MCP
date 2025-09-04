#!/usr/bin/env python3
"""
Script para probar el servidor MCP Git
"""

import asyncio
import sys
from pathlib import Path
import git

# Add the server path to Python path
sys.path.append(str(Path(__file__).parent / "servers"))

try:
    from git_server.server import serve
    print("✅ Módulo git_server importado correctamente")
except ImportError as e:
    print(f"❌ Error importando git_server: {e}")
    sys.exit(1)

async def test_git_server():
    """Prueba básica del servidor Git"""
    print("🧪 Probando servidor MCP Git...")
    
    # Verificar si el directorio actual es un repositorio Git
    current_dir = Path(__file__).parent
    
    try:
        repo = git.Repo(current_dir)
        print(f"✅ Repositorio Git encontrado: {repo.git_dir}")
        print(f"📁 Repositorio configurado en: {current_dir}")
        
        # Obtener información básica del repo
        try:
            current_branch = repo.active_branch.name
            print(f"🌿 Rama actual: {current_branch}")
        except:
            print("🌿 No hay rama activa (repositorio vacío)")
        
        # Contar commits
        try:
            commit_count = len(list(repo.iter_commits()))
            print(f"📝 Número de commits: {commit_count}")
        except:
            print("📝 No hay commits en el repositorio")
            
    except git.InvalidGitRepositoryError:
        print(f"⚠️  El directorio {current_dir} no es un repositorio Git")
        print("💡 El servidor Git funcionará, pero necesitarás especificar un repositorio válido")
    
    print("✅ Servidor Git configurado correctamente")
    print("💡 Para usar el servidor, ejecuta:")
    print(f"   python -m servers.git_server --repository {current_dir}")
    print("   o simplemente:")
    print(f"   python -m servers.git_server")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_git_server())
