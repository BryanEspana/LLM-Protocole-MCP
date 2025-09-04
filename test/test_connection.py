#!/usr/bin/env python3
"""
Script de prueba para verificar la conexión con Anthropic Claude
"""

from core.anthropic_client import ask_claude
from config.settings import ANTHROPIC_API_KEY

def test_anthropic_connection():
    """Prueba la conexión con Anthropic Claude"""
    print("🧪 Probando conexión con Anthropic Claude...")
    
    # Verificar que tenemos la API key
    if not ANTHROPIC_API_KEY:
        print("❌ Error: No se encontró la API key. Verifica tu archivo .env")
        return False
    
    print(f"✅ API Key cargada: {ANTHROPIC_API_KEY[:10]}...")
    
    try:
        # Hacer una pregunta simple a Claude
        test_prompt = "Hola, ¿puedes responder con 'Conexión exitosa' para confirmar que funciona?"
        
        print(f"📤 Enviando prompt: {test_prompt}")
        response = ask_claude(test_prompt)
        
        print(f"📥 Respuesta de Claude: {response}")
        print("✅ ¡Conexión exitosa con Anthropic Claude!")
        return True
        
    except Exception as e:
        print(f"❌ Error al conectar con Claude: {str(e)}")
        return False

if __name__ == "__main__":
    test_anthropic_connection()
