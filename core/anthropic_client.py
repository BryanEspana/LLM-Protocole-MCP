from anthropic import Anthropic
from config.settings import ANTHROPIC_API_KEY

client = Anthropic(api_key=ANTHROPIC_API_KEY)

def ask_claude(prompt, context=[]):
    """Envía un prompt a Anthropic Claude y devuelve la respuesta."""
    
    # Validar que el prompt no esté vacío
    if not prompt or not str(prompt).strip():
        raise ValueError("El prompt no puede estar vacío")
    
    # Limpiar el prompt
    clean_prompt = str(prompt).strip()
    
    # Construir mensajes - solo usar contexto si no está vacío y es válido
    messages = []
    
    # Agregar contexto válido
    if context and isinstance(context, list):
        for msg in context:
            if (isinstance(msg, dict) and 
                msg.get("role") in ["user", "assistant"] and 
                msg.get("content") and 
                str(msg.get("content")).strip()):
                messages.append({
                    "role": msg["role"],
                    "content": str(msg["content"]).strip()
                })
    
    # Agregar mensaje actual
    messages.append({"role": "user", "content": clean_prompt})
    
    try:
        print(f"[DEBUG] Enviando {len(messages)} mensajes a Claude...")
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=300,
            messages=messages
        )
        print(f"[DEBUG] Respuesta recibida de Claude")
        return response.content[0].text
    except Exception as e:
        print(f"[DEBUG] Error en API: {e}")
        raise Exception(f"Error en API de Claude: {e}")