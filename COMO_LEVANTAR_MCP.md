# 🚀 Cómo Levantar MCP Local

## Inicio Rápido

### 1. Activar entorno virtual
```bash
.venv\Scripts\activate
```

### 2. Crear directorios de trabajo
```bash
mkdir test_files
mkdir documents
```

### 3. Configurar API Key (opcional)
```bash
# Crear archivo .env
echo API_KEY=tu_api_key_de_anthropic > .env
```

### 4. Levantar el chatbot MCP
```bash
python main.py
```

## Comandos Básicos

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
