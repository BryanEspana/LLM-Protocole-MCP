# 🎮 Servidor MCP Remoto de Pokémon

Servidor MCP optimizado que se conecta a la API de Pokémon para proporcionar información completa sobre Pokémon.

## 🚀 Funciones Principales

### 1. **get_pokemon_info(pokemon_name)**
Obtiene información completa de un Pokémon específico.

**Ejemplo:**
```python
get_pokemon_info("pikachu")
```

**Respuesta:**
```json
{
  "success": true,
  "pokemon": {
    "id": 25,
    "name": "Pikachu",
    "height_m": 0.4,
    "weight_kg": 6.0,
    "base_experience": 112,
    "types": ["Electric"],
    "abilities": ["Static", "Lightning-Rod"],
    "stats": {
      "hp": 35,
      "attack": 55,
      "defense": 40,
      "speed": 90,
      "special-attack": 50,
      "special-defense": 50
    }
  }
}
```

### 2. **get_pokemon_evolution_chain(pokemon_name)**
Obtiene la cadena evolutiva completa de un Pokémon.

**Ejemplo:**
```python
get_pokemon_evolution_chain("charmander")
```

**Respuesta:**
```json
{
  "success": true,
  "pokemon_base": "Charmander",
  "evolution_chain": [
    {"name": "Charmander", "min_level": null},
    {"name": "Charmeleon", "min_level": 16},
    {"name": "Charizard", "min_level": 36}
  ],
  "evolution_string": "Charmander → Charmeleon → Charizard",
  "total_stages": 3
}
```

### 3. **get_pokemon_by_type(pokemon_type, limit=5)**
Obtiene lista de Pokémon de un tipo específico.

**Ejemplo:**
```python
get_pokemon_by_type("electric", 3)
```

**Respuesta:**
```json
{
  "success": true,
  "type": "Electric",
  "total_pokemon_of_type": 62,
  "showing": 3,
  "pokemon_list": [
    {"name": "Pikachu", "url": "..."},
    {"name": "Raichu", "url": "..."},
    {"name": "Magnemite", "url": "..."}
  ]
}
```

## 📦 Instalación

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar servidor
python server.py
```

## 🔧 Características Técnicas

- ✅ **Optimizado**: Uso de `httpx` async para requests HTTP
- ✅ **Manejo de errores**: Respuestas estructuradas con sugerencias
- ✅ **Límites**: Validación de parámetros de entrada
- ✅ **Context manager**: Gestión automática de conexiones HTTP
- ✅ **FastMCP**: Integración nativa con protocolo MCP
- ✅ **JSON estructurado**: Respuestas consistentes y parseables

## 🎯 Tipos de Pokémon Disponibles

```
normal, fire, water, electric, grass, ice, fighting, poison, 
ground, flying, psychic, bug, rock, ghost, dragon, dark, steel, fairy
```

## 🔗 Fuente de Datos

- **API**: [PokéAPI](https://pokeapi.co/)
- **Documentación**: https://pokeapi.co/docs/v2

## 🧪 Pruebas

```bash
# Ejecutar pruebas del helper
python pokemon_api_helper.py
```

¡El servidor está listo para integrarse con cualquier cliente MCP! 🚀
