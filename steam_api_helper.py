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

def call_steam_api_sync(function_name: str, *args, **kwargs):
    """Función sincrónica para llamar a las APIs async de Steam"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        if function_name == "get_player_summaries":
            result = loop.run_until_complete(get_player_summaries_helper(*args, **kwargs))
        elif function_name == "get_owned_games":
            result = loop.run_until_complete(get_owned_games_helper(*args, **kwargs))
        else:
            result = {"error": f"Función {function_name} no implementada"}
        
        loop.close()
        return result
        
    except Exception as e:
        return {"error": f"Error ejecutando API Steam: {str(e)}"}
