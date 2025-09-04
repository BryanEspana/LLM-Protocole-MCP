from anthropic import Anthropic
from config.settings import ANTHROPIC_API_KEY

client = Anthropic(api_key=ANTHROPIC_API_KEY)

def ask_claude(prompt, context=[]):
    """Envía un prompt a Anthropic Claude y devuelve la respuesta."""
    response = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=300,
        messages=context + [{"role": "user", "content": prompt}]
    )
    return response.content[0].text