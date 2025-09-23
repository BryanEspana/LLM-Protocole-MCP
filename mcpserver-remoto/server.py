#!/usr/bin/env python3
"""
Servidor MCP Remoto para API de Pokémon
Optimizado con FastMCP y 3 funciones principales
"""

import json
from fastmcp import FastMCP
from pokemon_api_helper import (
    get_pokemon_info_sync,
    get_evolution_chain_sync,
    get_pokemon_by_type_sync
)

# Crear servidor MCP
mcp = FastMCP("Pokemon-MCP-Server")


@mcp.tool()
def get_pokemon_info(pokemon_name: str) -> str:
    """
    Obtener información completa de un Pokémon específico.
    
    Args:
        pokemon_name: Nombre del Pokémon (ej: "pikachu", "charizard")
    
    Returns:
        Información detallada del Pokémon en formato JSON
    """
    try:
        result = get_pokemon_info_sync(pokemon_name)
        
        if result["success"]:
            pokemon = result["pokemon"]
            
            # Formatear respuesta optimizada
            response = {
                "success": True,
                "pokemon": {
                    "id": pokemon["id"],
                    "name": pokemon["name"],
                    "height_m": pokemon["height"],
                    "weight_kg": pokemon["weight"],
                    "base_experience": pokemon["base_experience"],
                    "types": pokemon["types"],
                    "abilities": pokemon["abilities"],
                    "stats": {
                        "hp": pokemon["stats"].get("hp", 0),
                        "attack": pokemon["stats"].get("attack", 0),
                        "defense": pokemon["stats"].get("defense", 0),
                        "speed": pokemon["stats"].get("speed", 0),
                        "special-attack": pokemon["stats"].get("special-attack", 0),
                        "special-defense": pokemon["stats"].get("special-defense", 0)
                    }
                }
            }
            
            return json.dumps(response, indent=2, ensure_ascii=False)
        else:
            error_response = {
                "success": False,
                "error": result["error"],
                "suggestion": "Verifica el nombre del Pokémon. Ejemplos: pikachu, charizard, blastoise"
            }
            return json.dumps(error_response, indent=2, ensure_ascii=False)
            
    except Exception as e:
        error_response = {
            "success": False,
            "error": f"Error interno del servidor: {str(e)}"
        }
        return json.dumps(error_response, indent=2, ensure_ascii=False)


@mcp.tool()
def get_pokemon_evolution_chain(pokemon_name: str) -> str:
    """
    Obtener la cadena evolutiva completa de un Pokémon.
    
    Args:
        pokemon_name: Nombre del Pokémon base (ej: "charmander", "bulbasaur")
    
    Returns:
        Cadena evolutiva completa en formato JSON
    """
    try:
        result = get_evolution_chain_sync(pokemon_name)
        
        if result["success"]:
            # Formatear cadena evolutiva
            evolution_names = [evo["name"] for evo in result["evolution_chain"]]
            evolution_arrow = " → ".join(evolution_names)
            
            response = {
                "success": True,
                "pokemon_base": result["pokemon"],
                "evolution_chain": result["evolution_chain"],
                "evolution_string": evolution_arrow,
                "total_stages": result["total_evolutions"]
            }
            
            return json.dumps(response, indent=2, ensure_ascii=False)
        else:
            error_response = {
                "success": False,
                "error": result["error"],
                "suggestion": "Verifica el nombre del Pokémon. Ejemplos: charmander, squirtle, bulbasaur"
            }
            return json.dumps(error_response, indent=2, ensure_ascii=False)
            
    except Exception as e:
        error_response = {
            "success": False,
            "error": f"Error interno del servidor: {str(e)}"
        }
        return json.dumps(error_response, indent=2, ensure_ascii=False)


@mcp.tool()
def get_pokemon_by_type(pokemon_type: str, limit: int = 5) -> str:
    """
    Obtener lista de Pokémon de un tipo específico.
    
    Args:
        pokemon_type: Tipo de Pokémon (ej: "fire", "water", "electric")
        limit: Número máximo de Pokémon a devolver (default: 5)
    
    Returns:
        Lista de Pokémon del tipo especificado en formato JSON
    """
    try:
        # Validar límite
        if limit < 1:
            limit = 1
        elif limit > 20:
            limit = 20
            
        result = get_pokemon_by_type_sync(pokemon_type, limit)
        
        if result["success"]:
            response = {
                "success": True,
                "type": result["type"],
                "total_pokemon_of_type": result["pokemon_count"],
                "showing": result["showing"],
                "pokemon_list": result["pokemon_list"]
            }
            
            return json.dumps(response, indent=2, ensure_ascii=False)
        else:
            # Sugerir tipos válidos
            valid_types = [
                "normal", "fire", "water", "electric", "grass", "ice",
                "fighting", "poison", "ground", "flying", "psychic", "bug",
                "rock", "ghost", "dragon", "dark", "steel", "fairy"
            ]
            
            error_response = {
                "success": False,
                "error": result["error"],
                "valid_types": valid_types,
                "suggestion": f"Usa uno de estos tipos: {', '.join(valid_types[:6])}..."
            }
            return json.dumps(error_response, indent=2, ensure_ascii=False)
            
    except Exception as e:
        error_response = {
            "success": False,
            "error": f"Error interno del servidor: {str(e)}"
        }
        return json.dumps(error_response, indent=2, ensure_ascii=False)


# Función de información del servidor
@mcp.tool()
def get_server_info() -> str:
    """
    Obtener información sobre el servidor MCP de Pokémon.
    
    Returns:
        Información del servidor y funciones disponibles
    """
    server_info = {
        "server_name": "Pokemon MCP Server",
        "version": "1.0.0",
        "description": "Servidor MCP optimizado para API de Pokémon",
        "available_functions": [
            {
                "name": "get_pokemon_info",
                "description": "Información completa de un Pokémon específico",
                "example": "get_pokemon_info('pikachu')"
            },
            {
                "name": "get_pokemon_evolution_chain",
                "description": "Cadena evolutiva completa de un Pokémon",
                "example": "get_pokemon_evolution_chain('charmander')"
            },
            {
                "name": "get_pokemon_by_type",
                "description": "Lista de Pokémon por tipo específico",
                "example": "get_pokemon_by_type('electric', 5)"
            }
        ],
        "status": "active",
        "api_source": "https://pokeapi.co/"
    }
    
    return json.dumps(server_info, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    print("🎮 Iniciando Servidor MCP de Pokémon...")
    print("📡 Funciones disponibles:")
    print("  • get_pokemon_info - Información de Pokémon")
    print("  • get_pokemon_evolution_chain - Cadenas evolutivas")
    print("  • get_pokemon_by_type - Pokémon por tipo")
    print("  • get_server_info - Info del servidor")
    print("✅ Servidor listo para recibir conexiones MCP")
    
    # Ejecutar servidor
    mcp.run()
