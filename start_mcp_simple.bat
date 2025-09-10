@echo off
title MCP Local - Setup y Ejecución
echo.
echo ████████████████████████████████████████████████████████████████
echo ███                  🚀 MCP LOCAL SETUP 🚀                   ███
echo ████████████████████████████████████████████████████████████████
echo.

echo 📋 Verificando configuración...

REM Verificar si existe el entorno virtual
if not exist ".venv" (
    echo ⚠️  Entorno virtual no existe. Creando...
    python -m venv .venv
    if errorlevel 1 (
        echo ❌ Error creando entorno virtual
        echo 💡 Verifica que Python esté instalado
        pause
        exit /b 1
    )
    echo ✅ Entorno virtual creado
) else (
    echo ✅ Entorno virtual encontrado
)

echo.
echo 🔧 Activando entorno e instalando dependencias...

REM Activar entorno virtual y ejecutar
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ Error activando entorno virtual
    echo 💡 Ejecuta manualmente: .venv\Scripts\activate
    pause
    exit /b 1
)

echo ✅ Entorno virtual activado

REM Instalar dependencias
pip install anthropic requests flask python-dotenv mcp GitPython click > nul 2>&1
if errorlevel 1 (
    echo ⚠️  Error instalando dependencias, probando con requirements.txt...
    pip install -r requirements.txt
)

echo ✅ Dependencias instaladas

echo.
echo 🚀 Iniciando MCP Local...
echo 💡 Se abrirá el menú principal
echo.

REM Ejecutar el programa principal
python main.py

echo.
echo 👋 MCP Local terminado
pause
