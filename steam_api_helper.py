#!/usr/bin/env python3
"""Helper para llamadas a la API de Steam"""

import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def get_player_summaries_helper(steamids: str):
    """Helper para obtener información de usuarios Steam"""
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

async def get_owned_games_helper(steamid: str, include_appinfo: bool = True, include_played_free_games: bool = True):
    """Helper para obtener juegos de un usuario"""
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

async def get_player_stats_helper(steamid: str):
    """Helper para obtener estadísticas generales del jugador"""
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/IPlayerService/GetSteamLevel/v1/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "format": "json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo estadísticas del usuario: {str(e)}"}

async def get_friends_list_helper(steamid: str):
    """Helper para obtener lista de amigos"""
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    url = "https://api.steampowered.com/ISteamUser/GetFriendList/v0001/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "format": "json",
        "relationship": "friend"
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo lista de amigos: {str(e)}"}

async def get_wishlist_helper(steamid: str):
    """Helper para obtener lista de juegos deseados (wishlist)"""
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    # La wishlist usa una API diferente sin key
    url = f"https://store.steampowered.com/wishlist/profiles/{steamid}/wishlistdata/"
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": f"Error obteniendo wishlist: {str(e)} (Nota: El perfil debe ser público)"}

async def get_game_playtime_helper(steamid: str, game_name: str):
    """Helper para obtener tiempo jugado de un juego específico por nombre"""
    steam_api_key = os.getenv("STEAM_API_KEY")
    timeout = int(os.getenv("HTTP_TIMEOUT", "10"))
    
    if not steam_api_key:
        return {"error": "STEAM_API_KEY no está configurada en .env"}
    
    # Primero obtenemos todos los juegos del usuario
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/"
    params = {
        "key": steam_api_key,
        "steamid": steamid,
        "format": "json",
        "include_appinfo": 1,
        "include_played_free_games": 1
    }
    
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            games_data = response.json()
            
            if 'response' not in games_data or 'games' not in games_data['response']:
                return {"error": "No se pudieron obtener los juegos del usuario"}
            
            games = games_data['response']['games']
            game_name_lower = game_name.lower().strip()
            
            # Buscar el juego por nombre (búsqueda flexible)
            found_games = []
            for game in games:
                if game.get('name'):
                    game_title = game['name'].lower()
                    # Búsqueda exacta
                    if game_name_lower == game_title:
                        found_games.append(game)
                    # Búsqueda parcial
                    elif game_name_lower in game_title or game_title in game_name_lower:
                        found_games.append(game)
            
            if not found_games:
                return {"error": f"No se encontró el juego '{game_name}' en tu biblioteca"}
            
            # Si hay múltiples coincidencias, tomar la primera o la más exacta
            best_match = found_games[0]
            for game in found_games:
                if game.get('name', '').lower() == game_name_lower:
                    best_match = game
                    break
            
            playtime_minutes = best_match.get('playtime_forever', 0)
            playtime_hours = playtime_minutes / 60
            
            return {
                "game_name": best_match.get('name', 'Desconocido'),
                "appid": best_match.get('appid', 0),
                "playtime_minutes": playtime_minutes,
                "playtime_hours": round(playtime_hours, 1),
                "playtime_2weeks": best_match.get('playtime_2weeks', 0)
            }
            
    except Exception as e:
        return {"error": f"Error buscando tiempo de juego: {str(e)}"}

def call_steam_api_sync(function_name: str, *args, **kwargs):
    """Función sincrónica para llamar a las APIs async de Steam"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        if function_name == "get_player_summaries":
            result = loop.run_until_complete(get_player_summaries_helper(*args, **kwargs))
        elif function_name == "get_owned_games":
            result = loop.run_until_complete(get_owned_games_helper(*args, **kwargs))
        elif function_name == "get_player_stats":
            result = loop.run_until_complete(get_player_stats_helper(*args, **kwargs))
        elif function_name == "get_friends_list":
            result = loop.run_until_complete(get_friends_list_helper(*args, **kwargs))
        elif function_name == "get_wishlist":
            result = loop.run_until_complete(get_wishlist_helper(*args, **kwargs))
        elif function_name == "get_game_playtime":
            result = loop.run_until_complete(get_game_playtime_helper(*args, **kwargs))
        else:
            result = {"error": f"Función {function_name} no implementada"}
        
        loop.close()
        return result
        
    except Exception as e:
        return {"error": f"Error ejecutando API Steam: {str(e)}"}
