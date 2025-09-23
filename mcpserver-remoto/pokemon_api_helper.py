#!/usr/bin/env python3
"""
Helper para la API de Pokémon - Optimizado y limpio
Funciones principales: información básica, evoluciones, y pokémon por tipo
"""

import httpx
import asyncio
import json
from typing import Dict, List, Any, Optional


class PokemonAPIHelper:
    """Helper optimizado para la API de Pokémon"""
    
    BASE_URL = "https://pokeapi.co/api/v2"
    TIMEOUT = 10
    
    def __init__(self):
        self.client = None
    
    async def __aenter__(self):
        self.client = httpx.AsyncClient(timeout=self.TIMEOUT)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.aclose()
    
    async def _make_request(self, endpoint: str) -> Optional[Dict[str, Any]]:
        """Hacer petición HTTP optimizada con manejo de errores"""
        try:
            if not self.client:
                raise Exception("Cliente HTTP no inicializado")
            
            url = f"{self.BASE_URL}/{endpoint}"
            response = await self.client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise Exception(f"Error HTTP {e.response.status_code}")
        except Exception as e:
            raise Exception(f"Error de conexión: {str(e)}")
    
    async def get_pokemon_info(self, pokemon_name: str) -> Dict[str, Any]:
        """
        Obtener información completa de un Pokémon
        """
        try:
            pokemon_name = pokemon_name.lower().strip()
            data = await self._make_request(f"pokemon/{pokemon_name}")
            
            if not data:
                return {
                    "success": False,
                    "error": f"Pokémon '{pokemon_name}' no encontrado"
                }
            
            # Extraer información relevante
            pokemon_info = {
                "id": data["id"],
                "name": data["name"].title(),
                "height": data["height"] / 10,  # decímetros a metros
                "weight": data["weight"] / 10,  # hectogramos a kg
                "base_experience": data["base_experience"],
                "types": [t["type"]["name"].title() for t in data["types"]],
                "abilities": [a["ability"]["name"].title() for a in data["abilities"]],
                "stats": {
                    stat["stat"]["name"]: stat["base_stat"] 
                    for stat in data["stats"]
                }
            }
            
            return {
                "success": True,
                "pokemon": pokemon_info
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_evolution_chain(self, pokemon_name: str) -> Dict[str, Any]:
        """
        Obtener cadena evolutiva completa de un Pokémon
        """
        try:
            pokemon_name = pokemon_name.lower().strip()
            
            # Primero obtener información básica del Pokémon
            pokemon_data = await self._make_request(f"pokemon/{pokemon_name}")
            if not pokemon_data:
                return {
                    "success": False,
                    "error": f"Pokémon '{pokemon_name}' no encontrado"
                }
            
            # Obtener species para acceso a evolution chain
            species_data = await self._make_request(f"pokemon-species/{pokemon_data['id']}")
            if not species_data:
                return {
                    "success": False,
                    "error": "No se pudo obtener información de especies"
                }
            
            # Obtener evolution chain
            evolution_url = species_data["evolution_chain"]["url"]
            evolution_id = evolution_url.split("/")[-2]
            evolution_data = await self._make_request(f"evolution-chain/{evolution_id}")
            
            if not evolution_data:
                return {
                    "success": False,
                    "error": "No se pudo obtener cadena evolutiva"
                }
            
            # Procesar cadena evolutiva
            def extract_evolutions(chain_data):
                evolutions = []
                current = chain_data["chain"]
                
                while current:
                    evolutions.append({
                        "name": current["species"]["name"].title(),
                        "min_level": None
                    })
                    
                    if current["evolves_to"]:
                        # Obtener nivel mínimo si existe
                        evolution_details = current["evolves_to"][0].get("evolution_details", [])
                        if evolution_details and evolution_details[0].get("min_level"):
                            evolutions[-1]["min_level"] = evolution_details[0]["min_level"]
                        
                        current = current["evolves_to"][0]
                    else:
                        break
                
                return evolutions
            
            evolutions = extract_evolutions(evolution_data)
            
            return {
                "success": True,
                "pokemon": pokemon_name.title(),
                "evolution_chain": evolutions,
                "total_evolutions": len(evolutions)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_pokemon_by_type(self, pokemon_type: str, limit: int = 5) -> Dict[str, Any]:
        """
        Obtener lista de Pokémon por tipo específico
        """
        try:
            pokemon_type = pokemon_type.lower().strip()
            
            # Obtener datos del tipo
            type_data = await self._make_request(f"type/{pokemon_type}")
            if not type_data:
                return {
                    "success": False,
                    "error": f"Tipo '{pokemon_type}' no encontrado"
                }
            
            # Extraer lista de Pokémon del tipo
            pokemon_list = []
            for pokemon_entry in type_data["pokemon"][:limit]:
                pokemon_name = pokemon_entry["pokemon"]["name"]
                pokemon_list.append({
                    "name": pokemon_name.title(),
                    "url": pokemon_entry["pokemon"]["url"]
                })
            
            return {
                "success": True,
                "type": pokemon_type.title(),
                "pokemon_count": len(type_data["pokemon"]),
                "showing": len(pokemon_list),
                "pokemon_list": pokemon_list
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Funciones sincrónicas para usar desde FastMCP
def get_pokemon_info_sync(pokemon_name: str) -> Dict[str, Any]:
    """Función sincrónica para obtener información de Pokémon"""
    async def _get_info():
        async with PokemonAPIHelper() as api:
            return await api.get_pokemon_info(pokemon_name)
    
    return asyncio.run(_get_info())


def get_evolution_chain_sync(pokemon_name: str) -> Dict[str, Any]:
    """Función sincrónica para obtener cadena evolutiva"""
    async def _get_evolution():
        async with PokemonAPIHelper() as api:
            return await api.get_evolution_chain(pokemon_name)
    
    return asyncio.run(_get_evolution())


def get_pokemon_by_type_sync(pokemon_type: str, limit: int = 5) -> Dict[str, Any]:
    """Función sincrónica para obtener Pokémon por tipo"""
    async def _get_by_type():
        async with PokemonAPIHelper() as api:
            return await api.get_pokemon_by_type(pokemon_type, limit)
    
    return asyncio.run(_get_by_type())


# Función de prueba
if __name__ == "__main__":
    # Pruebas rápidas
    print("🧪 Probando API de Pokémon...")
    
    # Prueba 1: Información básica
    result1 = get_pokemon_info_sync("pikachu")
    print(f"✅ Pikachu: {result1['success']}")
    
    # Prueba 2: Evoluciones
    result2 = get_evolution_chain_sync("charmander")
    print(f"✅ Evolución Charmander: {result2['success']}")
    
    # Prueba 3: Por tipo
    result3 = get_pokemon_by_type_sync("electric", 3)
    print(f"✅ Tipo Electric: {result3['success']}")
    
    print("🎮 API de Pokémon lista!")
