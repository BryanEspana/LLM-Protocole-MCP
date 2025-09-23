#!/usr/bin/env python3
"""
Chat mínimo para debug - sin MCP, solo Claude
"""

from core.anthropic_client import ask_claude
import sys

def minimal_chat():
    """Chat super simple para identificar el problema"""
    print("🤖 Chat Mínimo de Debug")
    print("💡 Escribe 'salir' para terminar\n")
    
    while True:
        print("[DEBUG] === INICIO DE LOOP ===")
        print("[DEBUG] Esperando input...")
        sys.stdout.flush()  # Forzar output
        
        try:
            user_input = input("Tú: ")
            print(f"[DEBUG] Input recibido: '{user_input}'")
            sys.stdout.flush()
        except Exception as e:
            print(f"[DEBUG] Error en input: {e}")
            continue
            
        if user_input.lower() == "salir":
            print("[DEBUG] Saliendo...")
            break
        
        if not user_input.strip():
            print("⚠️ Por favor, escribe algo.")
            continue

        print("[DEBUG] Preparando llamada a Claude...")
        sys.stdout.flush()
        
        try:
            print("[DEBUG] Llamando ask_claude...")
            sys.stdout.flush()
            
            answer = ask_claude(user_input, [])
            
            print("[DEBUG] Respuesta recibida")
            print(f"Claude: {answer}")
            sys.stdout.flush()
            
        except Exception as e:
            print(f"[DEBUG] Error con Claude: {e}")
            import traceback
            print(f"[DEBUG] Traceback completo:")
            traceback.print_exc()
            sys.stdout.flush()
        
        print("[DEBUG] === FIN DE LOOP ===\n")
        sys.stdout.flush()

if __name__ == "__main__":
    minimal_chat()