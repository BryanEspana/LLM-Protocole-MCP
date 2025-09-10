"""
MCP Custom Server Implementation
Servidor MCP personalizado para funcionalidades específicas del proyecto.
Implementa funcionalidades no triviales según los requisitos del proyecto.
"""

import logging
from pathlib import Path
from typing import Sequence, Optional, List, Dict, Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    TextContent,
    Tool,
)
from pydantic import BaseModel, Field

# Configure logging
logger = logging.getLogger(__name__)

# Pydantic models for tool parameters
class AnalyzeTextArgs(BaseModel):
    text: str = Field(description="Texto a analizar")
    analysis_type: str = Field(description="Tipo de análisis: sentiment, keywords, readability")

class ProcessDataArgs(BaseModel):
    data: List[str] = Field(description="Lista de datos a procesar")
    operation: str = Field(description="Operación: sort, filter, transform")

class CalculateStatsArgs(BaseModel):
    numbers: List[float] = Field(description="Lista de números para calcular estadísticas")

# Implementaciones de herramientas personalizadas

async def analyze_text_impl(text: str, analysis_type: str) -> str:
    """Analizar texto según el tipo especificado"""
    try:
        if analysis_type == "sentiment":
            # Análisis básico de sentimiento
            positive_words = ["bueno", "excelente", "genial", "perfecto", "increíble", "fantástico"]
            negative_words = ["malo", "terrible", "horrible", "pésimo", "awful", "terrible"]
            
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            if positive_count > negative_count:
                sentiment = "Positivo"
            elif negative_count > positive_count:
                sentiment = "Negativo"
            else:
                sentiment = "Neutro"
            
            return f"Análisis de sentimiento: {sentiment} (Positivas: {positive_count}, Negativas: {negative_count})"
        
        elif analysis_type == "keywords":
            # Extracción básica de palabras clave
            words = text.lower().split()
            # Filtrar palabras comunes
            stop_words = {"el", "la", "de", "que", "y", "a", "en", "un", "es", "se", "no", "te", "lo", "le", "da", "su", "por", "son", "con", "para", "al", "una", "con", "del", "las", "los"}
            keywords = [word for word in words if len(word) > 3 and word not in stop_words]
            # Contar frecuencias
            word_count = {}
            for word in keywords:
                word_count[word] = word_count.get(word, 0) + 1
            
            # Top 5 palabras más frecuentes
            top_keywords = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:5]
            return f"Palabras clave principales: {', '.join([f'{word}({count})' for word, count in top_keywords])}"
        
        elif analysis_type == "readability":
            # Análisis básico de legibilidad
            sentences = text.count('.') + text.count('!') + text.count('?')
            words = len(text.split())
            avg_words_per_sentence = words / max(sentences, 1)
            
            if avg_words_per_sentence < 15:
                level = "Fácil"
            elif avg_words_per_sentence < 25:
                level = "Moderado"
            else:
                level = "Difícil"
            
            return f"Legibilidad: {level} ({avg_words_per_sentence:.1f} palabras por oración)"
        
        else:
            return "Tipo de análisis no soportado. Opciones: sentiment, keywords, readability"
    
    except Exception as e:
        return f"Error en análisis: {str(e)}"

async def process_data_impl(data: List[str], operation: str) -> str:
    """Procesar lista de datos según la operación especificada"""
    try:
        if operation == "sort":
            sorted_data = sorted(data)
            return f"Datos ordenados: {sorted_data}"
        
        elif operation == "filter":
            # Filtrar elementos que contienen números
            filtered_data = [item for item in data if any(char.isdigit() for char in item)]
            return f"Datos filtrados (con números): {filtered_data}"
        
        elif operation == "transform":
            # Transformar a mayúsculas y agregar prefijo
            transformed_data = [f"PROC_{item.upper()}" for item in data]
            return f"Datos transformados: {transformed_data}"
        
        else:
            return "Operación no soportada. Opciones: sort, filter, transform"
    
    except Exception as e:
        return f"Error procesando datos: {str(e)}"

async def calculate_stats_impl(numbers: List[float]) -> str:
    """Calcular estadísticas básicas de una lista de números"""
    try:
        if not numbers:
            return "Lista vacía, no se pueden calcular estadísticas"
        
        # Estadísticas básicas
        count = len(numbers)
        total = sum(numbers)
        average = total / count
        minimum = min(numbers)
        maximum = max(numbers)
        
        # Mediana
        sorted_numbers = sorted(numbers)
        middle = count // 2
        if count % 2 == 0:
            median = (sorted_numbers[middle - 1] + sorted_numbers[middle]) / 2
        else:
            median = sorted_numbers[middle]
        
        # Rango
        range_val = maximum - minimum
        
        return f"""Estadísticas calculadas:
• Cantidad: {count}
• Suma: {total:.2f}
• Promedio: {average:.2f}
• Mediana: {median:.2f}
• Mínimo: {minimum:.2f}
• Máximo: {maximum:.2f}
• Rango: {range_val:.2f}"""
    
    except Exception as e:
        return f"Error calculando estadísticas: {str(e)}"

# Servidor MCP
async def serve() -> None:
    """Iniciar el servidor MCP personalizado"""
    server = Server("mcp-custom-server")

    @server.list_tools()
    async def list_tools() -> List[Tool]:
        return [
            Tool(
                name="analyze_text",
                description="Analizar texto: sentimiento, palabras clave, legibilidad",
                inputSchema=AnalyzeTextArgs.model_json_schema(),
            ),
            Tool(
                name="process_data",
                description="Procesar listas de datos: ordenar, filtrar, transformar",
                inputSchema=ProcessDataArgs.model_json_schema(),
            ),
            Tool(
                name="calculate_stats",
                description="Calcular estadísticas básicas de números",
                inputSchema=CalculateStatsArgs.model_json_schema(),
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> List[TextContent]:
        try:
            if name == "analyze_text":
                args = AnalyzeTextArgs(**arguments)
                result = await analyze_text_impl(args.text, args.analysis_type)
                return [TextContent(type="text", text=result)]
            
            elif name == "process_data":
                args = ProcessDataArgs(**arguments)
                result = await process_data_impl(args.data, args.operation)
                return [TextContent(type="text", text=result)]
            
            elif name == "calculate_stats":
                args = CalculateStatsArgs(**arguments)
                result = await calculate_stats_impl(args.numbers)
                return [TextContent(type="text", text=result)]
            
            else:
                return [TextContent(type="text", text=f"Herramienta desconocida: {name}")]
        
        except Exception as e:
            error_msg = f"Error ejecutando {name}: {str(e)}"
            logger.error(error_msg)
            return [TextContent(type="text", text=error_msg)]

    # Ejecutar servidor
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(serve())
