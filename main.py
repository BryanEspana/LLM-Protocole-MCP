from core.anthropic_client import ask_claude
from core.logger import log_interaction
from core.mcp_client import call_mcp
from config.settings import MCP_SERVERS

def main():
    print("🤖 Chatbot MCP iniciado. Escribe 'salir' para terminar.")
    context = []

    while True:
        user_input = input("Tú: ")
        if user_input.lower() == "salir":
            break

        log_interaction("user", user_input)

        # Enviar a Claude
        answer = ask_claude(user_input, context)
        log_interaction("claude", answer)
        print(f"Claude: {answer}")

        # Ejemplo: si detecta comando especial, usa MCP
        if "crear archivo" in user_input:
            res = call_mcp(MCP_SERVERS["filesystem"], "create_file", {"path": "README.md"})
            print("📂 MCP respuesta:", res)
            log_interaction("mcp", str(res))

        context.append({"role": "user", "content": user_input})
        context.append({"role": "assistant", "content": answer})

if __name__ == "__main__":
    main()