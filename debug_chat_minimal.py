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
        sys.stdout.flush()  # Forzar output
        
        try:
            user_input = input("Tú: ")
            sys.stdout.flush()
        except Exception as e:
            continue
            
        if user_input.lower() == "salir":
            break
        
        if not user_input.strip():
            print("⚠️ Por favor, escribe algo.")
            continue

        sys.stdout.flush()
        
        try:
            sys.stdout.flush()
            
            answer = ask_claude(user_input, [])
            
            print(f"Claude: {answer}")
            sys.stdout.flush()
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
        
        sys.stdout.flush()

if __name__ == "__main__":
    minimal_chat()