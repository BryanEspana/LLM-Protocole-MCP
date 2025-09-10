import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("API_KEY")

# Configuración de los 4 servidores MCP requeridos
MCP_SERVERS = {
    # MCP Locales (se levantan automáticamente)
    "filesystem": {
        "type": "local",
        "url": "stdio",  # Comunicación directa
        "description": "Manejo de archivos y directorios",
        "auto_start": True
    },
    "git": {
        "type": "local", 
        "url": "stdio",  # Comunicación directa
        "description": "Control de versiones Git",
        "auto_start": True
    },
    "custom": {
        "type": "local",
        "url": "stdio",  # Comunicación directa
        "description": "Servidor personalizado (por implementar)",
        "auto_start": True
    },
    # MCP Remoto (HTTP)
    "remote": {
        "type": "remote",
        "url": os.getenv("REMOTE_MCP_URL", "https://your-remote-mcp.herokuapp.com"),
        "description": "Servidor MCP remoto en la nube",
        "auto_start": False  # No se levanta, ya está en la nube
    }
}

# Configuración para detección automática de intents
MCP_INTENT_KEYWORDS = {
    "filesystem": [
        "crear archivo", "leer archivo", "escribir archivo", "editar archivo",
        "listar archivos", "buscar archivo", "eliminar archivo", "directorio",
        "carpeta", "file", "folder", "directory"
    ],
    "git": [
        "git status", "git commit", "git diff", "git log", "git branch",
        "repositorio", "commit", "rama", "cambios", "git", "repository",
        "branch", "merge", "pull", "push"
    ],
    "custom": [
        "analizar", "procesar", "calcular", "custom", "personalizado",
        # Agregar keywords específicas de tu implementación
    ],
    "remote": [
        "remoto", "nube", "cloud", "api externa", "servicio web",
        "consultar remoto", "remote", "external"
    ]
}