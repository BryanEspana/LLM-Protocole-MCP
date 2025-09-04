import requests
import json

def call_mcp(server_url, method, params=None):
    """Hace una llamada JSON-RPC a un servidor MCP."""
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {},
        "id": 1
    }
    response = requests.post(server_url, json=payload)
    return response.json()