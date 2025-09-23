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
        
        try:
            # Configurar directorios permitidos
            from servers.filesystem_server.server import set_allowed_directories
            test_dir = Path("./test_files")
            documents_dir = Path("./documents")
            set_allowed_directories([test_dir, documents_dir])
            
            if ("crear archivo" in input_lower or "crea archivo" in input_lower or "escribir archivo" in input_lower or 
                ("crea" in input_lower and "archivo" in input_lower) or ("crear" in input_lower and "archivo" in input_lower)):
                # Extraer nombre del archivo y contenido
                filename = "nuevo_archivo.txt"
                content = f"Archivo creado automáticamente por MCP\nFecha: {time.strftime('%Y-%m-%d %H:%M:%S')}\nSolicitud: {user_input}"
                
                # Buscar nombre de archivo en el input
                words = user_input.split()
                for i, word in enumerate(words):
                    if "archivo" in word.lower() and i + 1 < len(words):
                        potential_name = words[i + 1]
                        if not potential_name.startswith(("el", "la", "de", "en", "con", "que", "llamado")):
                            filename = potential_name if "." in potential_name else f"{potential_name}.txt"
                            break
                
                # Buscar también después de "llamado"
                if filename == "nuevo_archivo.txt":
                    for i, word in enumerate(words):
                        if word.lower() == "llamado" and i + 1 < len(words):
                            filename = words[i + 1]
                            if not "." in filename:
                                filename += ".txt"
                            break
                
                # Buscar contenido específico si se menciona
                if "contenido" in input_lower or "texto" in input_lower or "diga" in input_lower:
                    # Extraer contenido después de "contenido", "texto" o "diga"
                    content_start = -1
                    for i, word in enumerate(words):
                        if word.lower() in ["contenido", "texto", "diga"] and i + 1 < len(words):
                            content_start = i + 1
                            break
                    
                    if content_start != -1:
                        content_words = words[content_start:]
                        # Limitar el contenido hasta encontrar palabras que indican fin del contenido
                        end_words = ["en", "del", "de", "la", "el", "con", "para", "por", "raiz", "proyecto"]
                        limited_words = []
                        for word in content_words:
                            if word.lower() in end_words:
                                break
                            limited_words.append(word)
                        
                        if limited_words:
                            content = " ".join(limited_words)
                        else:
                            content = " ".join(content_words)
                        
                        # Limpiar comillas si las hay
                        content = content.strip('"\'')
                
                file_path = test_dir / filename
                file_path.write_text(content, encoding='utf-8')
                
                result = f"📁 MCP Filesystem: Archivo '{filename}' creado exitosamente en test_files/\nContenido: {content[:100]}{'...' if len(content) > 100 else ''}"
                log_interaction("mcp_filesystem", f"Archivo creado: {filename}")
                return result
            
            elif "listar" in input_lower or "mostrar archivos" in input_lower or "ver archivos" in input_lower:
                files = list(test_dir.glob("*"))
                file_list = [f.name for f in files if f.is_file()]
                dir_list = [f.name for f in files if f.is_dir()]
                
                result = f"📁 MCP Filesystem: Contenido de test_files/\n"
                if file_list:
                    result += f"Archivos ({len(file_list)}): {', '.join(file_list)}\n"
                if dir_list:
                    result += f"Directorios ({len(dir_list)}): {', '.join(dir_list)}\n"
                if not file_list and not dir_list:
                    result += "Directorio vacío"
                
                log_interaction("mcp_filesystem", f"Listado: {len(file_list)} archivos, {len(dir_list)} directorios")
                return result
            
            elif "leer archivo" in input_lower or "abrir archivo" in input_lower:
                # Buscar nombre de archivo a leer
                filename = None
                words = user_input.split()
                for i, word in enumerate(words):
                    if "archivo" in word.lower() and i + 1 < len(words):
                        filename = words[i + 1]
                        break
                
                if not filename:
                    return "❌ MCP Filesystem: No especificaste qué archivo leer"
                
                file_path = test_dir / filename
                if not file_path.exists():
                    return f"❌ MCP Filesystem: Archivo '{filename}' no encontrado en test_files/"
                
                content = file_path.read_text(encoding='utf-8')
                result = f"📁 MCP Filesystem: Contenido de '{filename}':\n{content}"
                log_interaction("mcp_filesystem", f"Archivo leído: {filename}")
                return result
            
            elif "eliminar archivo" in input_lower or "borrar archivo" in input_lower:
                # Buscar nombre de archivo a eliminar
                filename = None
                words = user_input.split()
                for i, word in enumerate(words):
                    if "archivo" in word.lower() and i + 1 < len(words):
                        filename = words[i + 1]
                        break
                
                if not filename:
                    return "❌ MCP Filesystem: No especificaste qué archivo eliminar"
                
                file_path = test_dir / filename
                if not file_path.exists():
                    return f"❌ MCP Filesystem: Archivo '{filename}' no encontrado en test_files/"
                
                file_path.unlink()
                result = f"📁 MCP Filesystem: Archivo '{filename}' eliminado exitosamente"
                log_interaction("mcp_filesystem", f"Archivo eliminado: {filename}")
                return result
            
            elif "crear directorio" in input_lower or "crear carpeta" in input_lower:
                # Buscar nombre de directorio a crear
                dirname = None
                words = user_input.split()
                for i, word in enumerate(words):
                    if word.lower() in ["directorio", "carpeta"] and i + 1 < len(words):
                        dirname = words[i + 1]
                        break
                
                if not dirname:
                    return "❌ MCP Filesystem: No especificaste el nombre del directorio"
                
                dir_path = test_dir / dirname
                dir_path.mkdir(exist_ok=True)
                result = f"📁 MCP Filesystem: Directorio '{dirname}' creado exitosamente en test_files/"
                log_interaction("mcp_filesystem", f"Directorio creado: {dirname}")
                return result
            
            else:
                return """📁 MCP Filesystem: Comandos disponibles:
• "crear archivo [nombre]" - Crear archivo nuevo
• "escribir archivo [nombre] con contenido [texto]" - Crear archivo con contenido específico
• "listar archivos" - Ver archivos en test_files/
• "leer archivo [nombre]" - Leer contenido de archivo
• "eliminar archivo [nombre]" - Eliminar archivo
• "crear directorio [nombre]" - Crear nueva carpeta"""
        
        except Exception as e:
            return f"❌ Error MCP Filesystem: {e}"
    
    def _execute_git_action(self, user_input):
        """Ejecutar acciones del git MCP"""
        input_lower = user_input.lower()
        
        try:
            import git
            repo = git.Repo(".")
            
            if "status" in input_lower or "estado" in input_lower:
                status = repo.git.status()
                result = f"🌿 MCP Git Status:\n{status}"
                log_interaction("mcp_git", "Git status ejecutado")
                return result
            
            elif "log" in input_lower or "commits" in input_lower or "historial" in input_lower:
                # Extraer número de commits si se especifica
                max_count = 5
                words = user_input.split()
                for i, word in enumerate(words):
                    if word.isdigit() and i > 0 and words[i-1].lower() in ["ultimos", "últimos", "last"]:
                        max_count = int(word)
                        break
                
                commits = list(repo.iter_commits(max_count=max_count))
                commit_info = []
                for commit in commits:
                    commit_info.append(f"• {commit.hexsha[:8]}: {commit.message.strip()}")
                
                result = f"🌿 MCP Git Log (últimos {len(commits)} commits):\n" + "\n".join(commit_info)
                log_interaction("mcp_git", f"Git log ejecutado: {len(commits)} commits")
                return result
            
            elif "commit" in input_lower and ("hacer" in input_lower or "realizar" in input_lower):
                # Extraer mensaje de commit
                message = "Commit realizado por MCP"
                words = user_input.split()
                
                # Buscar mensaje después de "commit" o "mensaje"
                message_start = -1
                for i, word in enumerate(words):
                    if word.lower() in ["commit", "mensaje"] and i + 1 < len(words):
                        message_start = i + 1
                        break
                
                if message_start != -1:
                    message = " ".join(words[message_start:])
                
                # Hacer add de todos los cambios
                repo.git.add(".")
                
                # Hacer commit
                commit = repo.index.commit(message)
                
                result = f"🌿 MCP Git: Commit realizado exitosamente\nHash: {commit.hexsha[:8]}\nMensaje: {message}"
                log_interaction("mcp_git", f"Commit realizado: {message[:50]}")
                return result
            
            elif "add" in input_lower or "agregar" in input_lower:
                # Extraer archivos a agregar
                files = ["."]  # Por defecto agregar todos
                words = user_input.split()
                
                # Buscar archivos específicos después de "add" o "agregar"
                add_start = -1
                for i, word in enumerate(words):
                    if word.lower() in ["add", "agregar"] and i + 1 < len(words):
                        add_start = i + 1
                        break
                
                if add_start != -1:
                    potential_files = words[add_start:]
                    if potential_files and potential_files[0] != "todos" and potential_files[0] != "all":
                        files = potential_files
                
                repo.git.add(files)
                files_str = "todos los archivos" if files == ["."] else ", ".join(files)
                result = f"🌿 MCP Git: Archivos agregados al staging area: {files_str}"
                log_interaction("mcp_git", f"Git add ejecutado: {files_str}")
                return result
            
            elif "branch" in input_lower or "rama" in input_lower:
                if "crear" in input_lower or "nueva" in input_lower:
                    # Crear nueva rama
                    branch_name = None
                    words = user_input.split()
                    for i, word in enumerate(words):
                        if word.lower() in ["rama", "branch"] and i + 1 < len(words):
                            branch_name = words[i + 1]
                            break
                    
                    if not branch_name:
                        return "❌ MCP Git: No especificaste el nombre de la rama"
                    
                    repo.create_head(branch_name)
                    result = f"🌿 MCP Git: Rama '{branch_name}' creada exitosamente"
                    log_interaction("mcp_git", f"Rama creada: {branch_name}")
                    return result
                else:
                    # Listar ramas
                    branches = [branch.name for branch in repo.branches]
                    current_branch = repo.active_branch.name
                    
                    result = f"🌿 MCP Git: Ramas disponibles:\n"
                    for branch in branches:
                        marker = " (actual)" if branch == current_branch else ""
                        result += f"• {branch}{marker}\n"
                    
                    log_interaction("mcp_git", f"Ramas listadas: {len(branches)} ramas")
                    return result
            
            elif "checkout" in input_lower or "cambiar" in input_lower:
                # Cambiar de rama
                branch_name = None
                words = user_input.split()
                for i, word in enumerate(words):
                    if word.lower() in ["checkout", "cambiar", "a"] and i + 1 < len(words):
                        branch_name = words[i + 1]
                        break
                
                if not branch_name:
                    return "❌ MCP Git: No especificaste a qué rama cambiar"
                
                repo.git.checkout(branch_name)
                result = f"🌿 MCP Git: Cambiado a la rama '{branch_name}'"
                log_interaction("mcp_git", f"Checkout a: {branch_name}")
                return result
            
            elif "diff" in input_lower or "cambios" in input_lower or "diferencias" in input_lower:
                diff = repo.git.diff()
                if diff:
                    result = f"🌿 MCP Git: Cambios no staged:\n{diff[:500]}{'...' if len(diff) > 500 else ''}"
                else:
                    result = "🌿 MCP Git: No hay cambios pendientes"
                log_interaction("mcp_git", "Git diff ejecutado")
                return result
            
            elif "reset" in input_lower or "deshacer" in input_lower:
                repo.index.reset()
                result = "🌿 MCP Git: Cambios staged deshechos (reset)"
                log_interaction("mcp_git", "Git reset ejecutado")
                return result
            
            else:
                return """🌿 MCP Git: Comandos disponibles:
• "git status" - Ver estado del repositorio
• "git log" - Ver historial de commits
• "hacer commit [mensaje]" - Crear commit con mensaje
• "git add [archivos]" - Agregar archivos al staging
• "crear rama [nombre]" - Crear nueva rama
• "git branch" - Listar ramas
• "cambiar a [rama]" - Cambiar de rama
• "git diff" - Ver cambios pendientes
• "git reset" - Deshacer cambios staged"""
        
        except Exception as e:
            return f"❌ Error MCP Git: {e}"
    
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
            elif any(keyword in input_lower for keyword in ["crear archivo", "crea archivo", "leer archivo", "escribir archivo", "listar archivos", "mostrar archivos", "ver archivos", "eliminar archivo", "borrar archivo", "crear directorio", "crear carpeta", "abrir archivo", "archivo", "archivos", "directorio", "carpeta"]):
                mcp_result = mcp_manager.execute_mcp_action("filesystem", user_input)
            elif any(keyword in input_lower for keyword in ["git", "commit", "rama", "ramas", "cambios", "repositorio", "repository", "branch", "add", "agregar", "checkout", "cambiar", "reset", "deshacer", "commits", "diferencias", "estado", "log", "historial"]):
                mcp_result = mcp_manager.execute_mcp_action("git", user_input)
        except Exception as e:
            pass  # Silenciar errores MCP
        
        try:
            # Preparar prompt con contexto MCP si aplica
            enhanced_prompt = user_input
            
            # Detectar si la pregunta es sobre temas que los MCPs pueden manejar
            pokemon_related = any(keyword in input_lower for keyword in ["pokemon", "pokémon", "pikachu", "charizard", "evolución", "tipo pokemon", "evolution", "pokemon info"])
            steam_related = any(keyword in input_lower for keyword in ["steam", "juego", "usuario steam", "logros", "achievements", "información usuario", "estadísticas", "stats", "amigos", "friends", "wishlist", "deseados", "horas", "tiempo"])
            filesystem_related = any(keyword in input_lower for keyword in ["crear archivo", "crea archivo", "leer archivo", "escribir archivo", "listar archivos", "mostrar archivos", "ver archivos", "eliminar archivo", "borrar archivo", "crear directorio", "crear carpeta", "abrir archivo", "archivo", "archivos", "directorio", "carpeta"])
            git_related = any(keyword in input_lower for keyword in ["git", "commit", "rama", "ramas", "cambios", "repositorio", "repository", "branch", "add", "agregar", "checkout", "cambiar", "reset", "deshacer", "commits", "diferencias", "estado", "log", "historial"])
            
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
                    elif filesystem_related:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se pudo realizar la operación de archivos en el sistema MCP de filesystem local. El resultado MCP fue: {mcp_result}\n\nSi necesitas realizar operaciones de archivos, puedes usar herramientas de búsqueda web para encontrar alternativas."
                    elif git_related:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se pudo realizar la operación de Git en el sistema MCP de Git local. El resultado MCP fue: {mcp_result}\n\nSi necesitas información sobre Git, puedes buscarla en internet usando herramientas de búsqueda web."
                    else:
                        enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información en los sistemas MCP disponibles. El resultado MCP fue: {mcp_result}\n\nSi necesitas información actualizada, puedes buscarla en internet usando herramientas de búsqueda web."
                else:
                    # MCP encontró información válida, usarla
                    enhanced_prompt = f"{user_input}\n\nContexto MCP: {mcp_result}\n\nResponde basándote en esta información MCP proporcionada."
            elif pokemon_related or steam_related or filesystem_related or git_related:
                # Si es sobre temas MCP pero no hay resultado MCP, especificar que no se encontró
                if pokemon_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre este Pokémon en la base de datos MCP de Pokémon (servidor Heroku). Si necesitas información actualizada sobre este Pokémon, puedes buscarla en internet usando herramientas de búsqueda web."
                elif steam_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se encontró información sobre Steam en la API MCP de Steam local. Si necesitas información actualizada sobre Steam, juegos o usuarios, puedes buscarla en internet usando herramientas de búsqueda web."
                elif filesystem_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se pudo realizar la operación de archivos en el sistema MCP de filesystem local. Si necesitas realizar operaciones de archivos, puedes usar herramientas de búsqueda web para encontrar alternativas."
                elif git_related:
                    enhanced_prompt = f"{user_input}\n\nIMPORTANTE: No se pudo realizar la operación de Git en el sistema MCP de Git local. Si necesitas información sobre Git, puedes buscarla en internet usando herramientas de búsqueda web."
            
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