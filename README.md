# LLM Protocole MCP


proyecto-mcp-chatbot/
│── README.md                 # Documentación del proyecto
│── requirements.txt          # Dependencias de Python
│── main.py                   # Punto de entrada del chatbot (consola)
│
├── config/
│   └── settings.py           # Configuración (API keys, rutas, etc.)
│
├── core/
│   ├── anthropic_client.py   # Cliente Anthropic (conexion con el LLM)
│   ├── mcp_client.py         # Cliente genérico para conectarse a servidores MCP
│   └── logger.py             # Manejo de logs de interacciones
│
├── servers/
│   ├── filesystem_server/    # Servidor MCP de Filesystem (oficial)
│   ├── git_server/           # Servidor MCP de Git (oficial)
│   └── custom_server/        # Tu servidor MCP propio
│       ├── server.py         # Implementación del servidor MCP
│       └── spec.json         # Definición MCP de tu servidor (endpoints, parámetros)
│
└── logs/
    └── interactions.log      # Historial de interacciones


    •	main.py → el chatbot en consola (lee input del usuario, pasa la consulta al LLM y usa MCP si hace falta).
	•	core/anthropic_client.py → maneja conexión con la API de Anthropic (Claude).
	•	core/mcp_client.py → módulo que sabe hablar con servidores MCP (por JSON-RPC).
	•	core/logger.py → guarda logs de todas las interacciones.
	•	servers/custom_server/ → aquí va el servidor MCP que tú implementes (ejemplo: análisis de ajedrez, estadísticas de texto, etc.).

⸻
