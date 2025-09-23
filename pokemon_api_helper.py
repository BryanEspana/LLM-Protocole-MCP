#!/usr/bin/env python3
"""
Helper para la API de Pokémon - Funciones sincrónicas para main.py
"""

import httpx
import asyncio
from typing import Dict, Any


async def get_pokemon_info_async(pokemon_name: str) -> Dict[str, Any]:
    """Obtener información de un Pokémon de forma asíncrona"""
    try:
        pokemon_name = pokemon_name.lower().strip()
        
        async with httpx.AsyncClient(timeout=10) as client:
            url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}"
            response = await client.get(url)
            
            if response.status_code == 404:
                return {
                    "success": False,
                    "error": f"Pokémon '{pokemon_name}' no encontrado"
                }
            
            response.raise_for_status()
            data = response.json()
            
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


async def get_evolution_chain_async(pokemon_name: str) -> Dict[str, Any]:
    """Obtener cadena evolutiva de forma asíncrona"""
    try:
        pokemon_name = pokemon_name.lower().strip()
        
        async with httpx.AsyncClient(timeout=10) as client:
            # Obtener información básica del Pokémon
            pokemon_url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}"
            pokemon_response = await client.get(pokemon_url)
            
            if pokemon_response.status_code == 404:
                return {
                    "success": False,
                    "error": f"Pokémon '{pokemon_name}' no encontrado"
                }
            
            pokemon_response.raise_for_status()
            pokemon_data = pokemon_response.json()
            
            # Obtener species para acceso a evolution chain
            species_url = f"https://pokeapi.co/api/v2/pokemon-species/{pokemon_data['id']}"
            species_response = await client.get(species_url)
            species_response.raise_for_status()
            species_data = species_response.json()
            
            # Obtener evolution chain
            evolution_url = species_data["evolution_chain"]["url"]
            evolution_response = await client.get(evolution_url)
            evolution_response.raise_for_status()
            evolution_data = evolution_response.json()
            
            # Procesar cadena evolutiva
            evolutions = []
            current = evolution_data["chain"]
            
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


async def get_pokemon_by_type_async(pokemon_type: str, limit: int = 5) -> Dict[str, Any]:
    """Obtener Pokémon por tipo de forma asíncrona"""
    try:
        pokemon_type = pokemon_type.lower().strip()
        
        async with httpx.AsyncClient(timeout=10) as client:
            url = f"https://pokeapi.co/api/v2/type/{pokemon_type}"
            response = await client.get(url)
            
            if response.status_code == 404:
                return {
                    "success": False,
                    "error": f"Tipo '{pokemon_type}' no encontrado"
                }
            
            response.raise_for_status()
            type_data = response.json()
            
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


# Funciones sincrónicas para usar desde main.py
def get_pokemon_info_sync(pokemon_name: str) -> Dict[str, Any]:
    """Función sincrónica para obtener información de Pokémon"""
    return asyncio.run(get_pokemon_info_async(pokemon_name))


def get_evolution_chain_sync(pokemon_name: str) -> Dict[str, Any]:
    """Función sincrónica para obtener cadena evolutiva"""
    return asyncio.run(get_evolution_chain_async(pokemon_name))


def get_pokemon_by_type_sync(pokemon_type: str, limit: int = 5) -> Dict[str, Any]:
    """Función sincrónica para obtener Pokémon por tipo"""
    return asyncio.run(get_pokemon_by_type_async(pokemon_type, limit))


# Función de prueba
if __name__ == "__main__":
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
