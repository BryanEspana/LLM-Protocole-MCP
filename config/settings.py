import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

ANTHROPIC_API_KEY = os.getenv("API_KEY")
MCP_SERVERS = {
    "filesystem": "http://localhost:4000",
    "git": "http://localhost:4001",
    "custom": "http://localhost:5000"
}