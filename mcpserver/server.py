import os
import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP

# Cargar variables de entorno
load_dotenv()

mcp = FastMCP("Steam-MCP-Server")

@mcp.tool()
async def get_player_summaries(steamids: str):
    """
    Obtiene información básica del perfil de usuarios de Steam.
    
    Args:
        steamids: ID(s) de Steam separados por comas (ej: "76561199025190000")

    Returns:
        Información del perfil de los usuarios especificados
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/"
    params = {
        "key": steam_api_key,
        "steamids": steamids
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo información de usuario: {str(e)}"}

@mcp.tool()
async def get_all_steam_apps():
    """
    Obtiene la lista completa de aplicaciones/juegos disponibles en Steam.

    Args:
        None
    
    Returns:
        Lista de todas las aplicaciones disponibles en Steam
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "30"))  # Mayor timeout para esta llamada
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamApps/GetAppList/v0002/"
    params = {
        "key": steam_api_key
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo lista de juegos: {str(e)}"}

@mcp.tool()
async def get_owned_games(steamid: str, include_appinfo: bool = True, include_played_free_games: bool = True):
    """
    Obtiene los juegos que posee un usuario de Steam.
    
    Args:
        steamid: ID de Steam del usuario
        include_appinfo: Incluir información adicional de las aplicaciones
        include_played_free_games: Incluir juegos gratuitos jugados
    
    Returns:
        Lista de juegos que posee el usuario
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "format": "json",
        "include_appinfo": 1 if include_appinfo else 0,
        "include_played_free_games": 1 if include_played_free_games else 0
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo juegos del usuario: {str(e)}"}
    
@mcp.tool()
async def get_recently_played_games(steamid: str, count: int = 10):
    """
    Obtiene los juegos jugados recientemente por un usuario.
    
    Args:
        steamid: ID de Steam del usuario
        count: Número de juegos a retornar (máximo 50)
    
    Returns:
        Lista de juegos jugados recientemente
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v0001/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "format": "json",
        "count": min(count, 50)  # Limitar a 50 máximo
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo juegos recientes: {str(e)}"}
    
@mcp.tool()
async def get_player_achievements(steamid: str, appid: str):
    """
    Obtiene los logros de un usuario para un juego específico.
    
    Args:
        steamid: ID de Steam del usuario
        appid: ID de la aplicación/juego
    
    Returns:
        Lista de logros del usuario para el juego especificado
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v0001/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "appid": appid,
        "format": "json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo logros del usuario: {str(e)}"}
    
@mcp.tool()
async def get_global_achievement_percentages(gameid: str):
    """
    Obtiene los porcentajes globales de logros para un juego.
    
    Args:
        gameid: ID del juego

    Returns:
        Porcentajes globales de logros para el juego especificado
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamUserStats/GetGlobalAchievementPercentagesForApp/v0002/"
    params = {
        "key": steam_api_key,
        "gameid": gameid,
        "format": "json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo porcentajes de logros: {str(e)}"}
    
@mcp.tool()
async def get_game_news(appid: str, count: int = 5, maxlength: int = 300):
    """
    Obtiene noticias de un juego específico.
    
    Args:
        appid: ID de la aplicación/juego
        count: Número de noticias a retornar
        maxlength: Longitud máxima del contenido de las noticias

    Returns:
        Noticias del juego especificado
    """
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamNews/GetNewsForApp/v0002/"
    params = {
        "key": steam_api_key,
        "appid": appid,
        "count": count,
        "maxlength": maxlength,
        "format": "json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo noticias del juego: {str(e)}"}

@mcp.tool()
async def get_app_details(appids: str, language: str = "spanish"):
    """
    Obtiene detalles completos de una o más aplicaciones de Steam.
    
    Args:
        appids: ID(s) de aplicación separados por comas
        language: Idioma para la información (spanish, english, etc.)

    Returns:
        Detalles completos de las aplicaciones especificadas
    """
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    url = "https://store.steampowered.com/api/appdetails"
    params = {
        "appids": appids,
        "l": language,
        "cc": "US"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo detalles de la aplicación: {str(e)}"}

if __name__ == "__main__":
    mcp.run(transport="stdio")