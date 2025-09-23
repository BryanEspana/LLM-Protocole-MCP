# LLM Protocole MCP

## 📁 Estructura del Proyecto

proyecto-mcp-chatbot/
│── README.md                 # Documentación del proyecto
│── requirements.txt          # Dependencias de Python
│── main.py                   # Punto de entrada del chatbot (consola)
│── test_connection.py        # Script de prueba de conexión con Anthropic
│── test_filesystem_server.py # Script de prueba del servidor filesystem
│── test_git_server.py        # Script de prueba del servidor Git
│── .env                      # Variables de entorno (API keys)
│
├── config/
│   └── settings.py           # Configuración (API keys, rutas, etc.)
│
├── core/
│   ├── anthropic_client.py   # Cliente Anthropic (conexion con el LLM)
│   ├── mcp_client.py         # Cliente genérico para conectarse a servidores MCP
│   └── logger.py             # Manejo de logs de interacciones
│
├── servers/
│   ├── filesystem_server/    # Servidor MCP de Filesystem (implementado)
│   │   ├── __init__.py       # Punto de entrada del servidor
│   │   ├── __main__.py       # Ejecutor principal
│   │   └── server.py         # Implementación completa del servidor
│   ├── git_server/           # Servidor MCP de Git (implementado)
│   │   ├── __init__.py       # Punto de entrada del servidor
│   │   ├── __main__.py       # Ejecutor principal
│   │   └── server.py         # Implementación completa del servidor
│   └── custom_server/        # Tu servidor MCP propio
│       ├── server.py         # Implementación del servidor MCP
│       └── spec.json         # Definición MCP de tu servidor (endpoints, parámetros)
│
└── logs/
    └── interactions.log      # Historial de interacciones

## 🚀 Estado Actual

### ✅ Completado
- ✅ **Entorno Python configurado** - Python 3.13.2 con entorno virtual
- ✅ **Librerías instaladas** - anthropic, requests, flask, python-dotenv, mcp, GitPython, click
- ✅ **API key de Anthropic configurada** - Funcionando correctamente
- ✅ **Cliente Anthropic operativo** - Conexión exitosa con Claude
- ✅ **Sistema de logging activo** - Guardando interacciones
- ✅ **Chatbot básico funcional** - Procesando entradas y respuestas
- ✅ **Servidor MCP Filesystem implementado** - Operaciones de archivos completas
- ✅ **Servidor MCP Git implementado** - Operaciones Git completas

### 🔧 Funcionalidades Implementadas

#### Core Components
- `main.py` → el chatbot en consola (lee input del usuario, pasa la consulta al LLM y usa MCP si hace falta).
- `core/anthropic_client.py` → maneja conexión con la API de Anthropic (Claude).
- `core/mcp_client.py` → módulo que sabe hablar con servidores MCP (por JSON-RPC).
- `core/logger.py` → guarda logs de todas las interacciones.

#### Servidor MCP Filesystem
- **Operaciones de archivos**: leer, escribir, editar archivos de texto
- **Operaciones de directorios**: crear, listar, eliminar directorios
- **Archivos multimedia**: leer imágenes y audio (base64)
- **Búsqueda de archivos**: buscar archivos por patrones
- **Información de archivos**: metadatos detallados
- **Control de acceso**: directorios permitidos configurables
- **Operaciones múltiples**: leer varios archivos simultáneamente

#### Servidor MCP Git
- **Control de versiones**: status, diff, log, show
- **Gestión de ramas**: crear, cambiar, listar ramas
- **Staging y commits**: add, reset, commit
- **Inicialización**: init para nuevos repositorios
- **Filtrado avanzado**: logs con filtros de fecha
- **Comparaciones**: diff entre ramas y commits
- **Historial detallado**: información completa de commits

## 🛠️ Comandos de Uso

### Probar conexión con Anthropic
```bash
python3 test_connection.py
```

### Ejecutar chatbot principal
```bash
python3 main.py
```

### Probar servidor filesystem
```bash
python3 test_filesystem_server.py
```

### Probar servidor Git
```bash
python3 test_git_server.py
```

### Ejecutar servidor filesystem
```bash
python3 -m servers.filesystem_server /ruta/permitida1 /ruta/permitida2
```

### Ejecutar servidor Git
```bash
python3 -m servers.git_server --repository /ruta/al/repositorio
# o para usar el repositorio actual:
python3 -m servers.git_server
```

## 📋 Próximos Pasos Disponibles

1. **Integrar servidores MCP con el chatbot principal**
2. **Crear servidor MCP personalizado**
3. **Mejorar detección de comandos en el chatbot**
4. **Implementar más funcionalidades MCP**
5. **Configurar servidores como servicios persistentes**

## 🔧 Herramientas Disponibles

### Filesystem Server (12 herramientas)
- `read_text_file` - Leer archivos de texto completos
- `read_media_file` - Leer archivos multimedia (base64)
- `read_multiple_files` - Leer varios archivos a la vez
- `write_file` - Crear/sobrescribir archivos
- `edit_file` - Editar archivos existentes
- `create_directory` - Crear directorios
- `list_directory` - Listar contenido de directorios
- `delete_file` - Eliminar archivos/directorios
- `move_file` - Mover/renombrar archivos
- `search_files` - Buscar archivos por patrones
- `get_file_info` - Obtener información detallada
- `list_allowed_directories` - Listar directorios permitidos

### Git Server (13 herramientas)
- `git_status` - Estado del repositorio
- `git_diff_unstaged` - Cambios no preparados
- `git_diff_staged` - Cambios preparados
- `git_diff` - Diferencias entre ramas/commits
- `git_commit` - Confirmar cambios
- `git_add` - Preparar archivos
- `git_reset` - Deshacer preparación
- `git_log` - Historial de commits (con filtros de fecha)
- `git_create_branch` - Crear nueva rama
- `git_checkout` - Cambiar de rama
- `git_show` - Mostrar contenido de commit
- `git_init` - Inicializar repositorio
- `git_branch` - Listar ramas (local/remote/all)

⸻
