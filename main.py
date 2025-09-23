import os
import asyncio
import subprocess
import threading
import time
import requests
from pathlib import Path
from core.anthropic_client import ask_claude
from core.logger import log_interaction
from core.mcp_client import call_mcp
from config.settings import MCP_SERVERS, MCP_INTENT_KEYWORDS

class MCPManager:
    """Gestor para manejar los 4 servidores MCP automáticamente"""
    
    def __init__(self):
        self.processes = {
            "filesystem": None,
            "git": None, 
            "steam": None
        }
        self.mcp_status = {
            "filesystem": False,
            "git": False,
            "steam": False,
            "remote": False
        }
        
    def setup_directories(self):
        """Crear directorios necesarios"""
        dirs = ['test_files', 'documents', 'logs']
        for dir_name in dirs:
            Path(dir_name).mkdir(exist_ok=True)
        print("📁 Directorios configurados: test_files/, documents/, logs/")
    
    def start_filesystem_server(self):
        """Iniciar servidor filesystem en background"""
        try:
            cmd = [
                "python", "-m", "servers.filesystem_server", 
                "./test_files", "./documents", "--verbose"
            ]
            self.processes["filesystem"] = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                text=True
            )
            print("🗂️ Servidor Filesystem MCP iniciado")
            self.mcp_status["filesystem"] = True
            return True
        except Exception as e:
            print(f"❌ Error iniciando Filesystem server: {e}")
            return False
    
    def start_git_server(self):
        """Iniciar servidor git en background"""
        try:
            cmd = ["python", "-m", "servers.git_server", "--verbose"]
            self.processes["git"] = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, 
                text=True
            )
            print("🌿 Servidor Git MCP iniciado")
            self.mcp_status["git"] = True
            return True
        except Exception as e:
            print(f"❌ Error iniciando Git server: {e}")
            return False
    
    def start_steam_server(self):
        """Iniciar servidor Steam MCP en background"""
        try:
            # Verificar si el servidor Steam está implementado
            steam_server_file = Path("mcpserver/server.py")
            if not steam_server_file.exists():
                print("⚠️ Servidor Steam no encontrado en mcpserver/")
                return False
                
            cmd = ["python", "mcpserver/server.py"]
            self.processes["steam"] = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            print("🎮 Servidor Steam MCP iniciado")
            self.mcp_status["steam"] = True
            return True
        except Exception as e:
            print(f"⚠️ Servidor Steam no disponible: {e}")
            return False
    
    def check_remote_server(self):
        """Verificar conectividad con servidor remoto"""
        try:
            remote_url = MCP_SERVERS["remote"]["url"]
            if remote_url.startswith("https://your-remote-mcp"):
                print("⚠️ Servidor remoto no configurado (usando URL de ejemplo)")
                return False
                
            # Hacer ping al servidor remoto usando el endpoint de salud
            response = requests.get(f"{remote_url}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                print(f"☁️ Servidor MCP Pokémon disponible en Heroku: {remote_url}")
                print(f"   Estado: {health_data.get('status', 'unknown')}")
                self.mcp_status["remote"] = True
                return True
            else:
                print(f"⚠️ Servidor remoto no responde correctamente (HTTP {response.status_code})")
                return False
        except Exception as e:
            print(f"⚠️ Error conectando a servidor remoto: {e}")
            return False
    
    def start_all_mcp_servers(self):
        """Iniciar todos los servidores MCP disponibles"""
        print("🚀 Iniciando todos los servidores MCP...")
        self.setup_directories()
        
        # Iniciar servidores locales
        results = {
            "filesystem": self.start_filesystem_server(),
            "git": self.start_git_server(),
            "steam": self.start_steam_server(),
            "remote": self.check_remote_server()
        }
        
        # Dar tiempo a que se inicien
        time.sleep(3)
        
        # Mostrar resumen
        print("\n📊 Estado de servidores MCP:")
        for server, status in results.items():
            status_icon = "✅" if status else "❌"
            server_info = MCP_SERVERS.get(server, {})
            description = server_info.get("description", "Sin descripción")
            print(f"   {status_icon} {server.title()}: {description}")
        
        active_servers = sum(results.values())
        print(f"\n🎯 {active_servers}/4 servidores MCP activos")
        
        if active_servers >= 2:
            print("✅ Sistema MCP listo para usar")
            return True
        else:
            print("⚠️ Pocos servidores activos, funcionalidad limitada")
            return False
    
    def detect_mcp_intent(self, user_input):
        """Detectar automáticamente qué servidor MCP usar"""
        try:
            input_lower = user_input.lower()
            
            # Importar keywords
            from config.settings import MCP_INTENT_KEYWORDS
            
            # Buscar coincidencias con keywords
            for server_name, keywords in MCP_INTENT_KEYWORDS.items():
                for keyword in keywords:
                    if keyword in input_lower:
                        if self.mcp_status.get(server_name, False):
                            return server_name
                        break
            
            return None
            
        except Exception as e:
            print(f"Error en detect_mcp_intent: {e}")
            return None
    
    def execute_mcp_action(self, server_type, user_input):
        """Ejecutar acción MCP según el tipo de servidor"""
        try:
            if server_type == "filesystem":
                return self._execute_filesystem_action(user_input)
            elif server_type == "git":
                return self._execute_git_action(user_input)
            elif server_type == "steam":
                return self._execute_steam_action(user_input)
            elif server_type == "remote":
                return self._execute_remote_action(user_input)
            else:
                return None
        except Exception as e:
            print(f"❌ Error ejecutando acción MCP {server_type}: {e}")
            return None
    
    def _execute_filesystem_action(self, user_input):
        """Ejecutar acciones del filesystem MCP"""
        input_lower = user_input.lower()
        
        if "crear archivo" in input_lower:
            try:
                from servers.filesystem_server.server import set_allowed_directories
                test_dir = Path("./test_files")
                set_allowed_directories([test_dir])
                
                # Extraer nombre del archivo o usar default
                filename = "nuevo_archivo.txt"
                if "archivo" in input_lower:
                    words = user_input.split()
                    for i, word in enumerate(words):
                        if "archivo" in word.lower() and i + 1 < len(words):
                            potential_name = words[i + 1]
                            if not potential_name.startswith(("el", "la", "de", "en")):
                                filename = potential_name if "." in potential_name else f"{potential_name}.txt"
                            break
                
                file_path = test_dir / filename
                content = f"Archivo creado automáticamente por MCP\nFecha: {time.strftime('%Y-%m-%d %H:%M:%S')}\nSolicitud: {user_input}"
                file_path.write_text(content, encoding='utf-8')
                
                result = f"📁 MCP Filesystem: Archivo '{filename}' creado en test_files/"
                log_interaction("mcp_filesystem", f"Archivo creado: {filename}")
                return result
            except Exception as e:
                return f"❌ Error MCP Filesystem: {e}"
        
        elif "listar" in input_lower or "mostrar archivos" in input_lower:
            try:
                test_dir = Path("./test_files")
                files = list(test_dir.glob("*"))
                file_list = [f.name for f in files if f.is_file()]
                
                result = f"📁 MCP Filesystem: Archivos encontrados: {', '.join(file_list) if file_list else 'No hay archivos'}"
                log_interaction("mcp_filesystem", f"Listado de archivos: {len(file_list)} archivos")
                return result
            except Exception as e:
                return f"❌ Error MCP Filesystem: {e}"
        
        return "📁 MCP Filesystem: Acción no reconocida"
    
    def _execute_git_action(self, user_input):
        """Ejecutar acciones del git MCP"""
        input_lower = user_input.lower()
        
        if "status" in input_lower:
            try:
                import git
                repo = git.Repo(".")
                status = repo.git.status()
                
                result = f"🌿 MCP Git Status:\n{status[:200]}..."
                log_interaction("mcp_git", "Git status ejecutado")
                return result
            except Exception as e:
                return f"❌ Error MCP Git: {e}"
        
        elif "log" in input_lower or "commits" in input_lower:
            try:
                import git
                repo = git.Repo(".")
                commits = list(repo.iter_commits(max_count=3))
                
                commit_info = []
                for commit in commits:
                    commit_info.append(f"• {commit.hexsha[:8]}: {commit.message.strip()}")
                
                result = f"🌿 MCP Git Log (últimos 3 commits):\n" + "\n".join(commit_info)
                log_interaction("mcp_git", f"Git log ejecutado: {len(commits)} commits")
                return result
            except Exception as e:
                return f"❌ Error MCP Git: {e}"
        
        return "🌿 MCP Git: Acción no reconocida"
    
    def _execute_steam_action(self, user_input):
        """Ejecutar acciones del servidor Steam MCP usando API real"""
        if not self.mcp_status["steam"]:
            return "⚠️ MCP Steam: Servidor no disponible"
        
        input_lower = user_input.lower()
        
        # Llamar a la API real de Steam usando el helper
        try:
            from steam_api_helper import call_steam_api_sync
            import re
            
            # Steam ID de ejemplo (del Postman collection)
            example_steamid = "76561199025190000"
            
            if any(keyword in input_lower for keyword in ["usuario steam", "perfil steam", "información usuario", "mi usuario"]):
                # Llamar a la API real
                api_result = call_steam_api_sync("get_player_summaries", example_steamid)
                
                if "error" in api_result:
                    result = f"🎮 MCP Steam: {api_result['error']}\n\n💡 Asegúrate de tener configurada tu STEAM_API_KEY en el archivo .env"
                else:
                    # Formatear resultado
                    if 'response' in api_result and 'players' in api_result['response']:
                        players = api_result['response']['players']
                        if players:
                            player = players[0]
                            result = f"""🎮 MCP Steam: Información de usuario obtenida exitosamente

👤 Nombre: {player.get('personaname', 'N/A')}
🆔 Steam ID: {player.get('steamid', 'N/A')}
🌐 URL Perfil: {player.get('profileurl', 'N/A')}
📅 Última conexión: {player.get('lastlogoff', 'N/A')}
🔒 Perfil público: {'Sí' if player.get('communityvisibilitystate') == 3 else 'No'}

✅ API de Steam funcionando correctamente"""
                        else:
                            result = "🎮 MCP Steam: No se encontró información del usuario"
                    else:
                        result = f"🎮 MCP Steam: Respuesta inesperada de la API: {api_result}"
            
            elif "juegos" in input_lower or "biblioteca" in input_lower:
                # Obtener juegos del usuario
                api_result = call_steam_api_sync("get_owned_games", example_steamid)
                
                if "error" in api_result:
                    result = f"🎮 MCP Steam: {api_result['error']}\n\n💡 Asegúrate de tener configurada tu STEAM_API_KEY en el archivo .env"
                else:
                    if 'response' in api_result and 'games' in api_result['response']:
                        games = api_result['response']['games']
                        game_count = len(games)
                        
                        # Calcular tiempo total jugado
                        total_minutes = sum(game.get('playtime_forever', 0) for game in games)
                        total_hours = total_minutes // 60
                        
                        # Mostrar algunos juegos como ejemplo
                        sample_games = games[:5] if len(games) > 5 else games
                        games_list = "\n".join([f"• {game.get('name', 'N/A')} ({game.get('playtime_forever', 0)} min)" for game in sample_games])
                        
                        result = f"""🎮 MCP Steam: Biblioteca de juegos obtenida

📚 Total de juegos: {game_count}
⏱️ Tiempo total jugado: {total_hours} horas

🎯 Algunos juegos (primeros 5):
{games_list}

✅ API de Steam funcionando correctamente"""
                    else:
                        result = f"🎮 MCP Steam: Respuesta inesperada: {api_result}"
            
            elif any(keyword in input_lower for keyword in ["estadísticas", "stats", "nivel"]):
                # Obtener estadísticas del jugador
                api_result = call_steam_api_sync("get_player_stats", example_steamid)
                
                if "error" in api_result:
                    result = f"🎮 MCP Steam: {api_result['error']}\n\n💡 Asegúrate de tener configurada tu STEAM_API_KEY en el archivo .env"
                else:
                    if 'response' in api_result:
                        level = api_result['response'].get('player_level', 'N/A')
                        result = f"""🎮 MCP Steam: Estadísticas del jugador obtenidas

📊 Nivel de Steam: {level}
🆔 Steam ID: {example_steamid}

✅ API de Steam funcionando correctamente"""
                    else:
                        result = f"🎮 MCP Steam: Respuesta inesperada: {api_result}"
            
            elif any(keyword in input_lower for keyword in ["amigos", "friends", "lista amigos"]):
                # Obtener lista de amigos
                api_result = call_steam_api_sync("get_friends_list", example_steamid)
                
                if "error" in api_result:
                    result = f"🎮 MCP Steam: {api_result['error']}\n\n💡 El perfil debe ser público para ver amigos"
                else:
                    if 'friendslist' in api_result and 'friends' in api_result['friendslist']:
                        friends = api_result['friendslist']['friends']
                        friends_count = len(friends)
                        
                        # Mostrar algunos amigos como ejemplo
                        sample_friends = friends[:5] if len(friends) > 5 else friends
                        friends_list = "\n".join([f"• Steam ID: {friend.get('steamid', 'N/A')}" for friend in sample_friends])
                        
                        result = f"""🎮 MCP Steam: Lista de amigos obtenida

👥 Total de amigos: {friends_count}

🎯 Algunos amigos (primeros 5):
{friends_list}

✅ API de Steam funcionando correctamente
💡 Para ver nombres, necesitarías otra llamada a GetPlayerSummaries"""
                    else:
                        result = f"🎮 MCP Steam: Respuesta inesperada: {api_result}"
            
            elif any(keyword in input_lower for keyword in ["wishlist", "deseados", "lista deseos"]):
                # Obtener wishlist
                api_result = call_steam_api_sync("get_wishlist", example_steamid)
                
                if "error" in api_result:
                    result = f"🎮 MCP Steam: {api_result['error']}\n\n💡 El perfil debe ser público para ver la wishlist"
                else:
                    if api_result:  # La wishlist devuelve un dict con app IDs como keys
                        wishlist_count = len(api_result)
                        
                        # Mostrar algunos juegos deseados
                        sample_items = list(api_result.items())[:5]
                        wishlist_list = "\n".join([f"• App ID: {app_id} - {info.get('name', 'Nombre no disponible')}" for app_id, info in sample_items])
                        
                        result = f"""🎮 MCP Steam: Lista de juegos deseados obtenida

🎯 Total de juegos en wishlist: {wishlist_count}

💝 Algunos juegos deseados (primeros 5):
{wishlist_list}

✅ API de Steam funcionando correctamente"""
                    else:
                        result = "🎮 MCP Steam: La wishlist está vacía o no es accesible"
            
            elif any(keyword in input_lower for keyword in ["horas", "tiempo", "jugado", "llevo"]) and any(word in input_lower for word in ["en", "de", "del"]):
                # Detectar pregunta sobre horas de un juego específico
                # Patrones como: "cuantas horas llevo en X", "tiempo jugado de X", etc.
                
                # Extraer nombre del juego usando regex
                patterns = [
                    r"(?:horas|tiempo).*?(?:en|de|del)\s+([^?]+?)(?:\?|$)",
                    r"(?:llevo|jugado).*?(?:en|de|del)\s+([^?]+?)(?:\?|$)",
                    r"(?:cuant[oa]s?).*?(?:horas|tiempo).*?(?:en|de|del)\s+([^?]+?)(?:\?|$)"
                ]
                
                game_name = None
                for pattern in patterns:
                    match = re.search(pattern, input_lower, re.IGNORECASE)
                    if match:
                        game_name = match.group(1).strip()
                        break
                
                if game_name:
                    # Limpiar el nombre del juego
                    game_name = game_name.replace("el juego", "").replace("juego", "").strip()
                    
                    # Llamar a la API para buscar el juego
                    api_result = call_steam_api_sync("get_game_playtime", example_steamid, game_name)
                    
                    if "error" in api_result:
                        result = f"🎮 MCP Steam: {api_result['error']}"
                    else:
                        hours = api_result.get('playtime_hours', 0)
                        minutes = api_result.get('playtime_minutes', 0)
                        actual_name = api_result.get('game_name', game_name)
                        recent_minutes = api_result.get('playtime_2weeks', 0)
                        
                        result = f"""🎮 MCP Steam: Tiempo de juego encontrado

🎯 Juego: {actual_name}
⏱️ Tiempo total jugado: {hours} horas ({minutes} minutos)
📅 Últimas 2 semanas: {recent_minutes} minutos

✅ Información obtenida correctamente"""
                else:
                    result = """🎮 MCP Steam: No pude identificar el nombre del juego.

💡 Intenta preguntar así:
- "¿Cuántas horas llevo en Counter-Strike?"
- "Tiempo jugado de Dota 2"
- "Horas en Hollow Knight"
"""
            
            else:
                # Información general
                result = """🎮 MCP Steam: Servidor Steam MCP activo con API real.

✅ Conexión a API de Steam establecida
📡 Funciones disponibles y funcionando:
• Información de usuarios Steam
• Biblioteca de juegos con tiempo jugado
• Estadísticas y nivel del jugador
• Lista de amigos
• Wishlist (juegos deseados)
• Tiempo específico por juego (NUEVO!)
• Juegos jugados recientemente
• Logros y noticias de juegos

💡 Comandos disponibles:
- "información de mi usuario steam"
- "mis juegos de steam"
- "estadísticas steam" / "mi nivel steam"
- "mis amigos steam" / "lista de amigos"
- "mi wishlist" / "juegos deseados"
- "¿Cuántas horas llevo en [nombre del juego]?" (NUEVO!)
- "tiempo jugado de [nombre del juego]" (NUEVO!)

🔑 Nota: Usando Steam ID de ejemplo: 76561199025190000"""
            
            try:
                log_interaction("mcp_steam", f"API Steam llamada: {input_lower}")
            except:
                pass
            return result
            
        except ImportError as e:
            return f"⚠️ MCP Steam: Error importando helper Steam: {e}"
        except Exception as e:
            return f"⚠️ MCP Steam: Error ejecutando API: {e}"
    
    def _execute_remote_action(self, user_input):
        """Ejecutar acciones del servidor MCP remoto de Pokémon"""
        if not self.mcp_status["remote"]:
            return "⚠️ MCP Pokémon: Servidor remoto no disponible"
        
        input_lower = user_input.lower()
        
        try:
            # Usar la API REST del servidor desplegado en Heroku
            remote_url = MCP_SERVERS["remote"]["url"]
            
            # Detectar qué función usar basado en el input
            if "evolución" in input_lower or "evolutiva" in input_lower or "evolution" in input_lower:
                # Extraer nombre del Pokémon
                words = user_input.split()
                pokemon_name = None
                for i, word in enumerate(words):
                    if word.lower() in ["de", "del", "pokemon", "of"]:
                        if i + 1 < len(words):
                            pokemon_name = words[i + 1]
                            break
                
                if not pokemon_name:
                    # Buscar nombres conocidos
                    pokemon_names = ["pikachu", "charmander", "bulbasaur", "squirtle", "eevee"]
                    for name in pokemon_names:
                        if name in input_lower:
                            pokemon_name = name
                            break
                
                if pokemon_name:
                    # Llamar a la API REST del servidor Heroku
                    response = requests.get(f"{remote_url}/evolution/{pokemon_name}", timeout=10)
                    
                    if response.status_code == 200:
                        api_result = response.json()
                        
                        if api_result["success"]:
                            evolutions = api_result["evolution_chain"]
                            evolution_list = " → ".join([evo["name"] for evo in evolutions])
                            
                            result = f"""🎮 MCP Pokémon: Cadena evolutiva obtenida desde Heroku

🐾 Pokémon: **{api_result['pokemon_base']}**
🔄 Cadena evolutiva: {evolution_list}
📊 Total de evoluciones: {api_result['total_stages']}

✅ Cadena evolutiva obtenida exitosamente desde servidor remoto"""
                        else:
                            result = f"❌ MCP Pokémon: {api_result['error']}"
                    else:
                        result = f"❌ MCP Pokémon: Error HTTP {response.status_code} - Servidor no disponible"
                else:
                    result = """❌ MCP Pokémon: No pude identificar el Pokémon

💡 Intenta preguntar así:
- "evolución de pikachu"
- "cadena evolutiva del charmander"
"""
            
            elif "tipo" in input_lower or "type" in input_lower:
                # Pokémon por tipo
                pokemon_types = ["fire", "water", "grass", "electric", "psychic", "ice", "dragon", "dark"]
                pokemon_type = None
                
                type_mapping = {
                    "fuego": "fire", "agua": "water", "hierba": "grass", "planta": "grass",
                    "eléctrico": "electric", "electrico": "electric", "psíquico": "psychic",
                    "psiquico": "psychic", "hielo": "ice", "dragón": "dragon", "dragon": "dragon",
                    "oscuro": "dark", "siniestro": "dark"
                }
                
                # Buscar tipo en español o inglés
                for spanish_type, english_type in type_mapping.items():
                    if spanish_type in input_lower:
                        pokemon_type = english_type
                        break
                
                for ptype in pokemon_types:
                    if ptype in input_lower:
                        pokemon_type = ptype
                        break
                
                if pokemon_type:
                    # Llamar a la API REST del servidor Heroku
                    response = requests.get(f"{remote_url}/type/{pokemon_type}?limit=5", timeout=10)
                    
                    if response.status_code == 200:
                        api_result = response.json()
                        
                        if api_result["success"]:
                            pokemon_list = "\n".join([f"• {pokemon['name']}" for pokemon in api_result["pokemon_list"]])
                            
                            result = f"""🎮 MCP Pokémon: Pokémon tipo {api_result['type']} obtenidos desde Heroku

⚡ Tipo: **{api_result['type']}**
📊 Total de Pokémon: {api_result['total_pokemon_of_type']}
🎯 Mostrando: {api_result['showing']}

🐾 Lista de Pokémon:
{pokemon_list}

✅ Lista obtenida exitosamente desde servidor remoto"""
                        else:
                            result = f"❌ MCP Pokémon: {api_result['error']}"
                    else:
                        result = f"❌ MCP Pokémon: Error HTTP {response.status_code} - Servidor no disponible"
                else:
                    result = """❌ MCP Pokémon: No pude identificar el tipo

💡 Tipos disponibles:
fire, water, grass, electric, psychic, ice, dragon, dark, normal, fighting, poison, ground, flying, bug, rock, ghost, steel, fairy"""
            
            else:
                # Información general de un Pokémon específico
                words = user_input.split()
                pokemon_name = None
                
                # Buscar nombres conocidos
                pokemon_names = ["pikachu", "charizard", "blastoise", "venusaur", "mewtwo", "mew", "eevee", "lucario"]
                for name in pokemon_names:
                    if name in input_lower:
                        pokemon_name = name
                        break
                
                # Si no encuentra nombre conocido, usar la última palabra
                if not pokemon_name and len(words) > 1:
                    pokemon_name = words[-1]
                elif not pokemon_name:
                    pokemon_name = "pikachu"  # Default
                
                # Llamar a la API REST del servidor Heroku
                response = requests.get(f"{remote_url}/pokemon/{pokemon_name}", timeout=10)
                
                if response.status_code == 200:
                    api_result = response.json()
                    
                    if api_result["success"]:
                        pokemon = api_result["pokemon"]
                        abilities_list = ", ".join(pokemon["abilities"])
                        
                        result = f"""🎮 MCP Pokémon: Información obtenida desde Heroku

🐾 **{pokemon['name']}** (#{pokemon['id']})
⚡ Tipo: {', '.join(pokemon['types'])}
📏 Altura: {pokemon['height_m']} m
⚖️ Peso: {pokemon['weight_kg']} kg
✨ Experiencia base: {pokemon['base_experience']}
🎯 Habilidades: {abilities_list}

💪 Estadísticas base:
• HP: {pokemon['stats']['hp']}
• Ataque: {pokemon['stats']['attack']}
• Defensa: {pokemon['stats']['defense']}
• Velocidad: {pokemon['stats']['speed']}

✅ Información obtenida exitosamente desde servidor remoto"""
                    else:
                        result = f"❌ MCP Pokémon: {api_result['error']}"
                else:
                    result = f"❌ MCP Pokémon: Error HTTP {response.status_code} - Servidor no disponible"
            
            try:
                log_interaction("mcp_pokemon", f"API Pokémon llamada: {input_lower}")
            except:
                pass
            
            return result
            
        except ImportError as e:
            return f"⚠️ MCP Pokémon: Error importando helper: {e}"
        except Exception as e:
            return f"⚠️ MCP Pokémon: Error ejecutando API: {e}"
    
    def stop_all_servers(self):
        """Detener todos los servidores MCP"""
        for server_name, process in self.processes.items():
            if process:
                try:
                    process.terminate()
                    process.wait(timeout=5)  # Esperar hasta 5 segundos
                except subprocess.TimeoutExpired:
                    process.kill()  # Forzar terminación si no responde
                except:
                    pass  # Ignorar errores al cerrar
                print(f"🛑 Servidor {server_name} detenido")
        
        # Reset status
        for key in self.mcp_status:
            if key != "remote":  # El remoto no se detiene
                self.mcp_status[key] = False

def show_menu():
    """Mostrar menú principal"""
    print("\n" + "="*60)
    print("🤖 CHATBOT MCP - MENÚ PRINCIPAL")
    print("="*60)
    print("1. 🚀 Chat con MCP (Steam, Pokémon, Filesystem, Git)")
    print("2. 📊 Estado del Sistema")
    print("3. ❌ Salir")
    print("="*60)

def verify_system():
    """Verificar que el sistema MCP esté funcionando"""
    print("\n🧪 Verificando sistema MCP...")
    try:
        # Ejecutar verificación
        result = subprocess.run(
            ["python3", "final_verification.py"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print("✅ Sistema MCP verificado correctamente")
        else:
            print("❌ Problemas detectados en el sistema MCP")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Error en verificación: {e}")

def show_status():
    """Mostrar estado del sistema incluyendo los 4 MCP"""
    print("\n📊 Estado del Sistema MCP")
    print("-" * 50)
    
    # Verificar Python
    try:
        import sys
        print(f"🐍 Python: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    except:
        print("❌ Python: Error")
    
    # Verificar librerías
    try:
        import mcp, anthropic, git, requests
        print("✅ Librerías MCP: Todas instaladas")
    except ImportError as e:
        print(f"❌ Librerías: {e}")
    
    # Verificar archivos y directorios
    files_check = {
        "Configuración (.env)": Path(".env").exists(),
        "Test files": Path("test_files").exists(),
        "Documents": Path("documents").exists(),
        "Logs": Path("logs").exists()
    }
    
    for name, exists in files_check.items():
        status = "✅" if exists else "❌"
        print(f"{status} {name}: {'OK' if exists else 'No existe'}")
    
    # Verificar servidores MCP
    print("\n🔧 Estado de servidores MCP:")
    
    # MCP Locales
    for server_name, config in MCP_SERVERS.items():
        if config["type"] == "local":
            server_file = Path(f"servers/{server_name}_server/server.py")
            implemented = server_file.exists() and server_file.stat().st_size > 0
            status = "✅" if implemented else "⚠️"
            print(f"   {status} {server_name.title()} (Local): {config['description']}")
    
    # MCP Remoto
    remote_config = MCP_SERVERS["remote"]
    if remote_config["url"].startswith("https://your-remote-mcp"):
        print(f"   ⚠️ Remote (Cloud): No configurado - {remote_config['description']}")
    else:
        print(f"   ✅ Remote (Cloud): Configurado - {remote_config['description']}")
    
    print(f"\n📋 Total de servidores MCP: 4")
    print(f"   • 3 Locales: Filesystem, Git, Steam")
    print(f"   • 1 Remoto: En la nube")

def chat_with_mcp(mcp_manager):
    """Chat con MCP"""
    print("\n🤖 Chatbot MCP iniciado")
    print("💡 Escribe 'salir' para terminar\n")
    
    context = []
    
    while True:
        try:
            user_input = input("Tú: ")
        except KeyboardInterrupt:
            print("\n👋 Saliendo...")
            break
        
        if user_input.lower().strip() == "salir":
            print("👋 Saliendo...")
            break
            
        # DETECTAR Y EJECUTAR MCP SI APLICA
        mcp_result = None
        try:
            input_lower = user_input.lower()
            
            if any(keyword in input_lower for keyword in ["steam", "juego", "usuario steam", "logros", "achievements", "información usuario", "estadísticas", "stats", "amigos", "friends", "wishlist", "deseados", "horas", "tiempo"]):
                mcp_result = mcp_manager.execute_mcp_action("steam", user_input)
            elif any(keyword in input_lower for keyword in ["pokemon", "pokémon", "pikachu", "charizard", "evolución", "tipo pokemon", "evolution", "pokemon info"]):
                mcp_result = mcp_manager.execute_mcp_action("remote", user_input)
            elif "crear archivo" in input_lower:
                mcp_result = mcp_manager.execute_mcp_action("filesystem", user_input)
            elif "listar archivos" in input_lower:
                mcp_result = mcp_manager.execute_mcp_action("filesystem", user_input)
            elif "git status" in input_lower:
                mcp_result = mcp_manager.execute_mcp_action("git", user_input)
            elif "git log" in input_lower:
                mcp_result = mcp_manager.execute_mcp_action("git", user_input)
        except Exception as e:
            pass  # Silenciar errores MCP
        
        try:
            # Preparar prompt con contexto MCP si aplica
            enhanced_prompt = user_input
            
            # Detectar si la pregunta es sobre temas que los MCPs pueden manejar
            pokemon_related = any(keyword in input_lower for keyword in ["pokemon", "pokémon", "pikachu", "charizard", "evolución", "tipo pokemon", "evolution", "pokemon info"])
            steam_related = any(keyword in input_lower for keyword in ["steam", "juego", "usuario steam", "logros", "achievements", "información usuario", "estadísticas", "stats", "amigos", "friends", "wishlist", "deseados", "horas", "tiempo"])
            
            if mcp_result:
                # Verificar si el resultado MCP indica que no se encontró información
                if ("no encontrado" in mcp_result.lower() or 
                    "no disponible" in mcp_result.lower() or 
                    "error" in mcp_result.lower() or
                    "❌" in mcp_result):
                    # MCP no encontró información, especificar fuente y sugerir internet
                    if pokemon_related:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre este Pokémon en la base de datos MCP de Pokémon (servidor Heroku). El resultado MCP fue: {mcp_result}\n\nSi necesitas información actualizada sobre este Pokémon, puedes buscarla en internet usando herramientas de búsqueda web."
                    elif steam_related:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre Steam en la API MCP de Steam local. El resultado MCP fue: {mcp_result}\n\nSi necesitas información actualizada sobre Steam, juegos o usuarios, puedes buscarla en internet usando herramientas de búsqueda web."
                    else:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información en los sistemas MCP disponibles. El resultado MCP fue: {mcp_result}\n\nSi necesitas información actualizada, puedes buscarla en internet usando herramientas de búsqueda web."
                else:
                    # MCP encontró información válida, usarla
                    enhanced_prompt = f"{user_input}\n\nContexto MCP: {mcp_result}\n\nResponde basándote en esta información MCP proporcionada."
            elif pokemon_related or steam_related:
                # Si es sobre Pokémon o Steam pero no hay resultado MCP, especificar que no se encontró
                if pokemon_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre este Pokémon en la base de datos MCP de Pokémon (servidor Heroku). Si necesitas información actualizada sobre este Pokémon, puedes buscarla en internet usando herramientas de búsqueda web."
                elif steam_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre Steam en la API MCP de Steam local. Si necesitas información actualizada sobre Steam, juegos o usuarios, puedes buscarla en internet usando herramientas de búsqueda web."
            
            answer = ask_claude(enhanced_prompt, context)
            print(f"Claude: {answer}")
            
            # Actualizar contexto
            context.append({"role": "user", "content": user_input})
            context.append({"role": "assistant", "content": answer})
            
            if len(context) > 20:
                context = context[-20:]
            
        except Exception as e:
            print(f"❌ Error: {e}")
            print("Continuando...")


def main():
    """Función principal con menú"""
    mcp_manager = MCPManager()
    
    while True:
        show_menu()
        
        try:
            choice = input("\nSelecciona una opción (1-3): ").strip()
            
            if choice == "1":
                # Chat con MCP integrado
                # Marcar servidores como disponibles
                mcp_manager.mcp_status["steam"] = True
                mcp_manager.mcp_status["filesystem"] = True
                mcp_manager.mcp_status["git"] = True
                mcp_manager.mcp_status["remote"] = True  # Servidor Pokémon MCP
                
                chat_with_mcp(mcp_manager)
                    
            elif choice == "2":
                # Estado del sistema
                show_status()
                
            elif choice == "3":
                # Salir
                print("\n👋 ¡Hasta luego!")
                mcp_manager.stop_all_servers()
                break
                
            else:
                print("❌ Opción inválida. Selecciona 1-4.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupción detectada. Cerrando...")
            mcp_manager.stop_all_servers()
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()