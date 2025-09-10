# 🚀 Cómo Levantar MCP Local

## Inicio Súper Rápido (Automático)

### 1. Activar entorno virtual
```bash
.venv\Scripts\activate
```

### 2. Ejecutar el programa principal
```bash
python main.py
```

### 3. Seleccionar opción 1 en el menú
```
🤖 CHATBOT MCP - MENÚ PRINCIPAL
============================================
1. 🚀 Levantar MCP Local y Chat  ← Selecciona esta opción
2. 💬 Chat Normal (sin MCP)
3. 🧪 Verificar Sistema MCP
4. 📊 Estado del Sistema
5. ❌ Salir
```

¡Ya está! El sistema hace todo automáticamente:
- ✅ Crea directorios necesarios
- ✅ Levanta servidores MCP en background
- ✅ Detecta automáticamente cuándo usar MCP
- ✅ No necesitas comandos manuales

## Funciones Automáticas del Menú

### Opción 1: 🚀 Levantar MCP Local y Chat
- Inicia automáticamente todos los servidores MCP
- Detecta cuando mencionas archivos o Git
- Ejecuta herramientas MCP sin comandos manuales

### Opción 2: 💬 Chat Normal 
- Chat básico con Claude (sin MCP)
- Para conversaciones normales

### Opción 3: 🧪 Verificar Sistema
- Ejecuta verificación completa automáticamente
- Te dice si todo está funcionando

### Opción 4: 📊 Estado del Sistema
- Muestra estado de Python, librerías, archivos
- Diagnóstico rápido

## Configuración Opcional

### API Key de Anthropic (opcional)
```bash
# Crear archivo .env
echo API_KEY=tu_api_key_de_anthropic > .env
```

## Detección Automática de los 4 MCP

El sistema detecta automáticamente cuándo usar cada servidor MCP:

**🗂️ Filesystem MCP (Local):**
- "crear archivo", "leer archivo", "escribir archivo"
- "listar archivos", "buscar archivo", "directorio"
- "carpeta", "file", "folder", "directory"

**🌿 Git MCP (Local):**
- "git status", "git commit", "git diff"
- "repositorio", "commit", "rama", "cambios"
- "git", "repository", "branch", "merge"

**🔧 Custom MCP (Local):**
- "analizar texto", "procesar datos", "calcular estadísticas"
- "sentiment", "keywords", "readability"
- "sort", "filter", "transform", "stats"

**☁️ Remote MCP (Nube):**
- "remoto", "nube", "cloud", "api externa"
- "servicio web", "consultar remoto", "remote"

## Los 4 Servidores MCP Implementados

### 1. 🗂️ Filesystem MCP (Local)
- **Herramientas**: 12 funciones de archivos
- **Auto-inicio**: ✅ Automático
- **Funciones**: Crear, leer, escribir, listar archivos

### 2. 🌿 Git MCP (Local) 
- **Herramientas**: 13 funciones de Git
- **Auto-inicio**: ✅ Automático
- **Funciones**: Status, commit, diff, log, branches

### 3. 🔧 Custom MCP (Local)
- **Herramientas**: 3 funciones personalizadas
- **Auto-inicio**: ✅ Automático
- **Funciones**: Análisis de texto, procesamiento de datos, estadísticas

### 4. ☁️ Remote MCP (Nube)
- **Herramientas**: Según implementación remota
- **Auto-inicio**: ❌ Ya está en la nube
- **Funciones**: Servicios web remotos

## Comandos Manuales (Solo si necesitas)

### Verificar manualmente
```bash
python final_verification.py
```

### Servidores independientes
```bash
# Filesystem
python -m servers.filesystem_server ./test_files ./documents

# Git  
python -m servers.git_server
```

## Solución de Problemas

### Error: PowerShell "execution of scripts is disabled"
```bash
# Cambiar política de ejecución de PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error: "Module not found"
```bash
# Activar entorno virtual
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### Error: API key
```bash
# Editar .env:
API_KEY=tu_api_key_aqui
```

### Sistema no responde
- Usar Opción 3 del menú para verificar
- Usar Opción 4 para ver estado

### Si el entorno virtual no existe
```bash
# Crear entorno virtual
python -m venv .venv

# Activar
.venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

¡Ahora todo es automático! 🎉

### Probar que todo funcione
```bash
python final_verification.py
```

### Ejecutar servidores MCP independientes

#### Servidor Filesystem
```bash
python -m servers.filesystem_server ./test_files ./documents --verbose
```

#### Servidor Git
```bash
python -m servers.git_server --verbose
```

### Probar servidores
```bash
python test_filesystem_server.py
python test_git_server.py
```

## Herramientas Disponibles

- **Filesystem Server**: 12 herramientas (leer, escribir, buscar archivos)
- **Git Server**: 13 herramientas (status, commit, diff, branches)
- **Total**: 25 herramientas MCP funcionando

## Solución de Problemas

### Error: "Module not found"
```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

### Error: "API key not configured"
```bash
# Editar .env y agregar:
API_KEY=tu_api_key_aqui
```

### Error: "Access denied"
```bash
# Ejecutar con directorios permitidos:
python -m servers.filesystem_server ./test_files
```

¡Listo! Tu MCP local ya está funcionando 
