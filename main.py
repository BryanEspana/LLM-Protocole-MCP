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
            "custom": None
        }
        self.mcp_status = {
            "filesystem": False,
            "git": False,
            "custom": False,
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
    
    def start_custom_server(self):
        """Iniciar servidor custom en background"""
        try:
            # Verificar si el servidor custom está implementado
            custom_server_file = Path("servers/custom_server/server.py")
            if not custom_server_file.exists() or custom_server_file.stat().st_size == 0:
                print("⚠️ Servidor Custom no implementado aún")
                return False
                
            cmd = ["python", "-m", "servers.custom_server", "--verbose"]
            self.processes["custom"] = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            print("🔧 Servidor Custom MCP iniciado")
            self.mcp_status["custom"] = True
            return True
        except Exception as e:
            print(f"⚠️ Servidor Custom no disponible: {e}")
            return False
    
    def check_remote_server(self):
        """Verificar conectividad con servidor remoto"""
        try:
            remote_url = MCP_SERVERS["remote"]["url"]
            if remote_url.startswith("https://your-remote-mcp"):
                print("⚠️ Servidor remoto no configurado (usando URL de ejemplo)")
                return False
                
            # Hacer ping al servidor remoto
            response = requests.get(f"{remote_url}/health", timeout=5)
            if response.status_code == 200:
                print("☁️ Servidor MCP remoto disponible")
                self.mcp_status["remote"] = True
                return True
            else:
                print("⚠️ Servidor remoto no responde correctamente")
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
            "custom": self.start_custom_server(),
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
        """Detectar automáticamente qué servidor MCP usar - VERSION DEBUG"""
        print(f"[DEBUG] detect_mcp_intent llamado con: '{user_input}'")
        
        try:
            input_lower = user_input.lower()
            print(f"[DEBUG] Input en minúsculas: '{input_lower}'")
            
            # Verificar si MCP_INTENT_KEYWORDS existe
            try:
                from config.settings import MCP_INTENT_KEYWORDS
                print(f"[DEBUG] MCP_INTENT_KEYWORDS importado: {MCP_INTENT_KEYWORDS}")
            except Exception as e:
                print(f"[DEBUG] Error importando MCP_INTENT_KEYWORDS: {e}")
                return None
            
            # Buscar coincidencias con keywords
            detected_servers = []
            
            for server_name, keywords in MCP_INTENT_KEYWORDS.items():
                print(f"[DEBUG] Verificando server {server_name} con keywords {keywords}")
                for keyword in keywords:
                    if keyword in input_lower:
                        print(f"[DEBUG] Keyword '{keyword}' encontrado para server {server_name}")
                        if self.mcp_status.get(server_name, False):
                            detected_servers.append(server_name)
                            print(f"[DEBUG] Server {server_name} agregado (status: activo)")
                        else:
                            print(f"[DEBUG] Server {server_name} no agregado (status: inactivo)")
                        break
            
            print(f"[DEBUG] Servers detectados: {detected_servers}")
            # Devolver el primer servidor detectado o None
            result = detected_servers[0] if detected_servers else None
            print(f"[DEBUG] Resultado final: {result}")
            return result
            
        except Exception as e:
            print(f"[DEBUG] Error en detect_mcp_intent: {e}")
            return None
    
    def execute_mcp_action(self, server_type, user_input):
        """Ejecutar acción MCP según el tipo de servidor"""
        try:
            if server_type == "filesystem":
                return self._execute_filesystem_action(user_input)
            elif server_type == "git":
                return self._execute_git_action(user_input)
            elif server_type == "custom":
                return self._execute_custom_action(user_input)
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
    
    def _execute_custom_action(self, user_input):
        """Ejecutar acciones del servidor custom"""
        if not self.mcp_status["custom"]:
            return "⚠️ MCP Custom: Servidor no implementado aún"
        
        # Aquí iría la lógica específica de tu servidor custom
        result = "🔧 MCP Custom: Funcionalidad personalizada (por implementar)"
        log_interaction("mcp_custom", "Acción custom ejecutada")
        return result
    
    def _execute_remote_action(self, user_input):
        """Ejecutar acciones del servidor remoto"""
        if not self.mcp_status["remote"]:
            return "⚠️ MCP Remoto: Servidor no disponible"
        
        try:
            remote_url = MCP_SERVERS["remote"]["url"]
            # Hacer llamada HTTP al servidor remoto
            response = requests.post(
                f"{remote_url}/execute",
                json={"action": user_input},
                timeout=10
            )
            
            if response.status_code == 200:
                result = f"☁️ MCP Remoto: {response.json().get('result', 'Ejecutado correctamente')}"
                log_interaction("mcp_remote", "Acción remota ejecutada")
                return result
            else:
                return f"⚠️ MCP Remoto: Error {response.status_code}"
        except Exception as e:
            return f"❌ Error MCP Remoto: {e}"
    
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
    print("1. 🚀 Levantar MCP Local y Chat")
    print("2. 💬 Chat Normal (sin MCP)")
    print("3. 🧪 Verificar Sistema MCP")
    print("4. 📊 Estado del Sistema")
    print("5. ❌ Salir")
    print("="*60)

def verify_system():
    """Verificar que el sistema MCP esté funcionando"""
    print("\n🧪 Verificando sistema MCP...")
    try:
        # Ejecutar verificación
        result = subprocess.run(
            ["python", "final_verification.py"],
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
    
    print(f"\n📋 Total de servidores MCP: 4 (según requisitos del proyecto)")
    print(f"   • 3 Locales: Filesystem, Git, Custom")
    print(f"   • 1 Remoto: En la nube")

def chat_with_mcp(mcp_manager):
    """
    Chat híbrido: Usa exactamente la misma lógica de chat_normal()
    pero añade mensaje informativo sobre MCP
    """
    print("\n🤖 Chatbot MCP iniciado con 4 servidores automáticos")
    print("💡 MCP disponible pero usando chat estándar por estabilidad")
    print("💡 Escribe 'salir' para terminar\n")
    
    context = []

    while True:
        user_input = input("Tú: ")
        if user_input.lower() == "salir":
            break

        # LOGGING - exactamente igual a chat_normal
        try:
            log_interaction("user", user_input)
        except:
            pass

        # CHAT PRINCIPAL - exactamente igual a chat_normal
        try:
            answer = ask_claude(user_input, context)
            
            try:
                log_interaction("claude", answer)
            except:
                pass
                
            print(f"Claude: {answer}")
            
            # Actualizar contexto - exactamente igual a chat_normal
            context.append({"role": "user", "content": user_input})
            context.append({"role": "assistant", "content": answer})
            
            # Limitar contexto
            if len(context) > 20:
                context = context[-20:]
                
        except Exception as e:
            print(f"❌ Error con Claude: {e}")
            print("💡 Verifica tu API key en el archivo .env")

# En main.py, reemplazar la llamada:
# chat_with_mcp(mcp_manager)
# por:
# chat_with_mcp_hybrid(mcp_manager)
def chat_normal():
    """Chat normal sin MCP"""
    print("\n💬 Chat normal iniciado (sin MCP)")
    print("💡 Escribe 'salir' para terminar\n")
    
    context = []

    while True:
        user_input = input("Tú: ")
        if user_input.lower() == "salir":
            break

        try:
            log_interaction("user", user_input)
        except:
            pass

        try:
            answer = ask_claude(user_input, context)
            try:
                log_interaction("claude", answer)
            except:
                pass
            print(f"Claude: {answer}")
            
            # Actualizar contexto
            context.append({"role": "user", "content": user_input})
            context.append({"role": "assistant", "content": answer})
            
            # Limitar contexto
            if len(context) > 20:
                context = context[-20:]
                
        except Exception as e:
            print(f"❌ Error con Claude: {e}")
            print("💡 Verifica tu API key en el archivo .env")

def main():
    """Función principal con menú"""
    mcp_manager = MCPManager()
    
    while True:
        show_menu()
        
        try:
            choice = input("\nSelecciona una opción (1-5): ").strip()
            
            if choice == "1":
                # Levantar todos los MCP y Chat
                if mcp_manager.start_all_mcp_servers():
                    try:
                        chat_with_mcp(mcp_manager)
                    finally:
                        print("\n🛑 Deteniendo servidores MCP...")
                        mcp_manager.stop_all_servers()
                else:
                    print("❌ No se pudieron iniciar todos los servidores MCP")
                    print("💡 Puedes usar la opción 2 para chat sin MCP")
                    
            elif choice == "2":
                # Chat normal
                chat_normal()
                
            elif choice == "3":
                # Verificar sistema
                verify_system()
                
            elif choice == "4":
                # Estado del sistema
                show_status()
                
            elif choice == "5":
                # Salir
                print("\n👋 ¡Hasta luego!")
                mcp_manager.stop_all_servers()
                break
                
            else:
                print("❌ Opción inválida. Selecciona 1-5.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupción detectada. Cerrando...")
            mcp_manager.stop_all_servers()
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()