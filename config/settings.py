import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("API_KEY")

# Configuración de los servidores MCP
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
    "steam": {
        "type": "local",
        "url": "stdio",  # Comunicación directa
        "description": "API de Steam para información de juegos y usuarios",
        "auto_start": True
    },
    # MCP Remoto (HTTP)
    "remote": {
        "type": "remote",
        "url": "https://pokemon-mcp-server-d676ba91272c.herokuapp.com",
        "description": "Servidor MCP remoto de Pokémon desplegado en Heroku",
        "auto_start": False  # No se levanta, ya está en la nube
    }
}

# Configuración para detección automática de intents
MCP_INTENT_KEYWORDS = {
    "filesystem": [
        "crear archivo", "leer archivo", "escribir archivo", "editar archivo",
        "listar archivos", "mostrar archivos", "ver archivos", "buscar archivo", 
        "eliminar archivo", "borrar archivo", "directorio", "carpeta", 
        "crear directorio", "crear carpeta", "abrir archivo", "file", "folder", 
        "directory", "archivo", "archivos"
    ],
    "git": [
        "git status", "git commit", "git diff", "git log", "git branch",
        "hacer commit", "realizar commit", "estado git", "historial git",
        "repositorio", "commit", "rama", "ramas", "cambios", "git", "repository",
        "branch", "merge", "pull", "push", "add", "agregar", "checkout", 
        "cambiar", "crear rama", "nueva rama", "reset", "deshacer", "commits",
        "diferencias", "estado", "log", "historial"
    ],
    "steam": [
        "steam", "juego", "juegos", "usuario steam", "perfil steam", 
        "logros", "achievements", "biblioteca steam", "juegos recientes",
        "noticias juego", "aplicación steam", "steamid", "steam api",
        "información usuario", "games", "player", "owned games",
        "estadísticas steam", "stats", "nivel steam", "amigos steam",
        "friends", "lista amigos", "wishlist", "juegos deseados",
        "lista deseos", "mis amigos", "horas", "tiempo", "jugado", "llevo",
        "cuantas horas", "tiempo jugado", "horas en", "tiempo en"
    ],
    "remote": [
        "pokemon", "pokémon", "pikachu", "charizard", "evolución", "evolution",
        "tipo pokemon", "pokemon tipo", "fire pokemon", "water pokemon",
        "electric pokemon", "grass pokemon", "pokemon info", "info pokemon",
        "cadena evolutiva", "evolution chain", "pokemon list", "lista pokemon"
    ]
}