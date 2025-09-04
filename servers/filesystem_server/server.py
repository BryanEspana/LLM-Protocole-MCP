"""
MCP Filesystem Server Implementation
Provides filesystem operations through the Model Context Protocol.
"""

import os
import shutil
import logging
import mimetypes
import base64
from pathlib import Path
from typing import List, Dict, Any, Optional, Sequence
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    TextContent,
    Tool,
)
from pydantic import BaseModel, Field

# Configure logging
logger = logging.getLogger(__name__)

# Global list of allowed directories
allowed_directories: List[Path] = []


def set_allowed_directories(directories: List[Path]) -> None:
    """Set the allowed directories for filesystem operations."""
    global allowed_directories
    allowed_directories = [Path(d).resolve() for d in directories]
    logger.info(f"Set allowed directories: {allowed_directories}")


def is_path_allowed(path: Path) -> bool:
    """Check if a path is within allowed directories."""
    try:
        resolved_path = Path(path).resolve()
        for allowed_dir in allowed_directories:
            try:
                resolved_path.relative_to(allowed_dir)
                return True
            except ValueError:
                continue
        return False
    except Exception:
        return False


def validate_path(path: str) -> Path:
    """Validate and return a Path object if it's allowed."""
    path_obj = Path(path)
    if not is_path_allowed(path_obj):
        raise ValueError(f"Access denied: Path '{path}' is not within allowed directories")
    return path_obj.resolve()


# Pydantic models for tool parameters
class ReadTextFileArgs(BaseModel):
    path: str = Field(description="Path to the file to read")
    head: Optional[int] = Field(default=None, description="Number of lines to read from the beginning")
    tail: Optional[int] = Field(default=None, description="Number of lines to read from the end")


class ReadMediaFileArgs(BaseModel):
    path: str = Field(description="Path to the media file to read")


class ReadMultipleFilesArgs(BaseModel):
    paths: List[str] = Field(description="List of file paths to read")


class WriteFileArgs(BaseModel):
    path: str = Field(description="Path where to write the file")
    content: str = Field(description="Content to write to the file")


class EditFileArgs(BaseModel):
    path: str = Field(description="Path to the file to edit")
    edits: List[Dict[str, Any]] = Field(description="List of edits to apply")


class CreateDirectoryArgs(BaseModel):
    path: str = Field(description="Path of the directory to create")


class ListDirectoryArgs(BaseModel):
    path: str = Field(description="Path to the directory to list")


class DeleteFileArgs(BaseModel):
    path: str = Field(description="Path to the file or directory to delete")


class MoveFileArgs(BaseModel):
    source: str = Field(description="Source path")
    destination: str = Field(description="Destination path")


class SearchFilesArgs(BaseModel):
    path: str = Field(description="Directory path to search in")
    pattern: str = Field(description="Search pattern (supports wildcards)")


class GetFileInfoArgs(BaseModel):
    path: str = Field(description="Path to get information about")


async def serve(directories: List[Path] = None) -> None:
    """Start the MCP filesystem server."""
    
    # Set allowed directories
    if directories:
        set_allowed_directories(directories)
    
    if not allowed_directories:
        logger.warning("No allowed directories specified. Server will have limited functionality.")
    
    server = Server("mcp-filesystem")

    @server.list_tools()
    async def list_tools() -> List[Tool]:
        return [
            Tool(
                name="read_text_file",
                description="Read the complete contents of a text file",
                inputSchema=ReadTextFileArgs.model_json_schema(),
            ),
            Tool(
                name="read_media_file",
                description="Read a media file (image, audio) and return base64 encoded content",
                inputSchema=ReadMediaFileArgs.model_json_schema(),
            ),
            Tool(
                name="read_multiple_files",
                description="Read multiple files simultaneously",
                inputSchema=ReadMultipleFilesArgs.model_json_schema(),
            ),
            Tool(
                name="write_file",
                description="Create a new file or overwrite an existing file with content",
                inputSchema=WriteFileArgs.model_json_schema(),
            ),
            Tool(
                name="edit_file", 
                description="Apply edits to a file",
                inputSchema=EditFileArgs.model_json_schema(),
            ),
            Tool(
                name="create_directory",
                description="Create a new directory (and parent directories if needed)",
                inputSchema=CreateDirectoryArgs.model_json_schema(),
            ),
            Tool(
                name="list_directory",
                description="List the contents of a directory",
                inputSchema=ListDirectoryArgs.model_json_schema(),
            ),
            Tool(
                name="delete_file",
                description="Delete a file or directory",
                inputSchema=DeleteFileArgs.model_json_schema(),
            ),
            Tool(
                name="move_file",
                description="Move or rename a file or directory",
                inputSchema=MoveFileArgs.model_json_schema(),
            ),
            Tool(
                name="search_files",
                description="Search for files matching a pattern",
                inputSchema=SearchFilesArgs.model_json_schema(),
            ),
            Tool(
                name="get_file_info",
                description="Get detailed information about a file or directory",
                inputSchema=GetFileInfoArgs.model_json_schema(),
            ),
            Tool(
                name="list_allowed_directories",
                description="List all directories the server is allowed to access",
                inputSchema={},
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> List[TextContent]:
        try:
            if name == "read_text_file":
                args = ReadTextFileArgs(**arguments)
                return await read_text_file(args.path, args.head, args.tail)
            
            elif name == "read_media_file":
                args = ReadMediaFileArgs(**arguments)
                return await read_media_file(args.path)
            
            elif name == "read_multiple_files":
                args = ReadMultipleFilesArgs(**arguments)
                return await read_multiple_files(args.paths)
            
            elif name == "write_file":
                args = WriteFileArgs(**arguments)
                return await write_file(args.path, args.content)
            
            elif name == "edit_file":
                args = EditFileArgs(**arguments)
                return await edit_file(args.path, args.edits)
            
            elif name == "create_directory":
                args = CreateDirectoryArgs(**arguments)
                return await create_directory(args.path)
            
            elif name == "list_directory":
                args = ListDirectoryArgs(**arguments)
                return await list_directory(args.path)
            
            elif name == "delete_file":
                args = DeleteFileArgs(**arguments)
                return await delete_file(args.path)
            
            elif name == "move_file":
                args = MoveFileArgs(**arguments)
                return await move_file(args.source, args.destination)
            
            elif name == "search_files":
                args = SearchFilesArgs(**arguments)
                return await search_files(args.path, args.pattern)
            
            elif name == "get_file_info":
                args = GetFileInfoArgs(**arguments)
                return await get_file_info(args.path)
            
            elif name == "list_allowed_directories":
                return await list_allowed_directories_tool()
            
            else:
                raise ValueError(f"Unknown tool: {name}")
        
        except Exception as e:
            logger.error(f"Error executing tool {name}: {str(e)}")
            return [TextContent(type="text", text=f"Error: {str(e)}")]

    # Tool implementations
    async def read_text_file(path: str, head: Optional[int] = None, tail: Optional[int] = None) -> List[TextContent]:
        """Read a text file with optional head/tail limiting."""
        if head is not None and tail is not None:
            raise ValueError("Cannot specify both head and tail parameters")
        
        file_path = validate_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if head is not None:
                    lines = []
                    for i, line in enumerate(f):
                        if i >= head:
                            break
                        lines.append(line.rstrip('\n\r'))
                    content = '\n'.join(lines)
                elif tail is not None:
                    lines = f.readlines()
                    content = ''.join(lines[-tail:]).rstrip('\n\r')
                else:
                    content = f.read()
            
            return [TextContent(type="text", text=content)]
        
        except UnicodeDecodeError:
            return [TextContent(type="text", text=f"Error: File '{path}' is not a valid text file (encoding issue)")]

    async def read_media_file(path: str) -> List[TextContent]:
        """Read a media file and return base64 encoded content."""
        file_path = validate_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {path}")
        
        # Get MIME type
        mime_type, _ = mimetypes.guess_type(str(file_path))
        
        if not mime_type or not (mime_type.startswith('image/') or mime_type.startswith('audio/')):
            raise ValueError(f"File '{path}' is not a supported media file")
        
        try:
            with open(file_path, 'rb') as f:
                content = base64.b64encode(f.read()).decode('utf-8')
            
            return [TextContent(
                type="text", 
                text=f"Media file: {path}\nMIME type: {mime_type}\nBase64 content: {content}"
            )]
        
        except Exception as e:
            raise ValueError(f"Error reading media file: {str(e)}")

    async def read_multiple_files(paths: List[str]) -> List[TextContent]:
        """Read multiple files simultaneously."""
        results = []
        
        for path in paths:
            try:
                file_result = await read_text_file(path)
                results.append(f"=== File: {path} ===\n{file_result[0].text}")
            except Exception as e:
                results.append(f"=== File: {path} ===\nError: {str(e)}")
        
        return [TextContent(type="text", text="\n\n".join(results))]

    async def write_file(path: str, content: str) -> List[TextContent]:
        """Write content to a file."""
        file_path = validate_path(path)
        
        # Create parent directories if they don't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return [TextContent(type="text", text=f"Successfully wrote to file: {path}")]
        
        except Exception as e:
            raise ValueError(f"Error writing file: {str(e)}")

    async def edit_file(path: str, edits: List[Dict[str, Any]]) -> List[TextContent]:
        """Apply edits to a file (simplified implementation)."""
        file_path = validate_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        # For now, implement a simple line replacement
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for edit in edits:
                if 'line' in edit and 'content' in edit:
                    line_num = edit['line'] - 1  # Convert to 0-based indexing
                    if 0 <= line_num < len(lines):
                        lines[line_num] = edit['content'] + '\n'
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            return [TextContent(type="text", text=f"Successfully edited file: {path}")]
        
        except Exception as e:
            raise ValueError(f"Error editing file: {str(e)}")

    async def create_directory(path: str) -> List[TextContent]:
        """Create a directory."""
        dir_path = validate_path(path)
        
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
            return [TextContent(type="text", text=f"Successfully created directory: {path}")]
        
        except Exception as e:
            raise ValueError(f"Error creating directory: {str(e)}")

    async def list_directory(path: str) -> List[TextContent]:
        """List directory contents."""
        dir_path = validate_path(path)
        
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {path}")
        
        if not dir_path.is_dir():
            raise ValueError(f"Path is not a directory: {path}")
        
        try:
            items = []
            for item in sorted(dir_path.iterdir()):
                item_type = "directory" if item.is_dir() else "file"
                items.append(f"{item.name} ({item_type})")
            
            if not items:
                content = f"Directory '{path}' is empty"
            else:
                content = f"Contents of '{path}':\n" + "\n".join(items)
            
            return [TextContent(type="text", text=content)]
        
        except Exception as e:
            raise ValueError(f"Error listing directory: {str(e)}")

    async def delete_file(path: str) -> List[TextContent]:
        """Delete a file or directory."""
        file_path = validate_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Path not found: {path}")
        
        try:
            if file_path.is_file():
                file_path.unlink()
                return [TextContent(type="text", text=f"Successfully deleted file: {path}")]
            elif file_path.is_dir():
                shutil.rmtree(file_path)
                return [TextContent(type="text", text=f"Successfully deleted directory: {path}")]
            else:
                raise ValueError(f"Cannot delete: {path}")
        
        except Exception as e:
            raise ValueError(f"Error deleting: {str(e)}")

    async def move_file(source: str, destination: str) -> List[TextContent]:
        """Move or rename a file or directory."""
        source_path = validate_path(source)
        dest_path = validate_path(destination)
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source not found: {source}")
        
        try:
            # Create parent directories for destination if needed
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.move(str(source_path), str(dest_path))
            return [TextContent(type="text", text=f"Successfully moved '{source}' to '{destination}'")]
        
        except Exception as e:
            raise ValueError(f"Error moving file: {str(e)}")

    async def search_files(path: str, pattern: str) -> List[TextContent]:
        """Search for files matching a pattern."""
        search_path = validate_path(path)
        
        if not search_path.exists():
            raise FileNotFoundError(f"Search path not found: {path}")
        
        if not search_path.is_dir():
            raise ValueError(f"Search path is not a directory: {path}")
        
        try:
            matches = list(search_path.glob(pattern))
            
            if not matches:
                content = f"No files found matching pattern '{pattern}' in '{path}'"
            else:
                files = [str(match.relative_to(search_path)) for match in matches]
                content = f"Found {len(files)} files matching '{pattern}' in '{path}':\n" + "\n".join(files)
            
            return [TextContent(type="text", text=content)]
        
        except Exception as e:
            raise ValueError(f"Error searching files: {str(e)}")

    async def get_file_info(path: str) -> List[TextContent]:
        """Get detailed information about a file or directory."""
        file_path = validate_path(path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Path not found: {path}")
        
        try:
            stat = file_path.stat()
            info = [
                f"Path: {path}",
                f"Type: {'Directory' if file_path.is_dir() else 'File'}",
                f"Size: {stat.st_size} bytes",
                f"Modified: {stat.st_mtime}",
                f"Created: {stat.st_ctime}",
                f"Permissions: {oct(stat.st_mode)[-3:]}",
            ]
            
            return [TextContent(type="text", text="\n".join(info))]
        
        except Exception as e:
            raise ValueError(f"Error getting file info: {str(e)}")

    async def list_allowed_directories_tool() -> List[TextContent]:
        """List all allowed directories."""
        if not allowed_directories:
            content = "No allowed directories configured"
        else:
            dirs = [str(d) for d in allowed_directories]
            content = f"Allowed directories ({len(dirs)}):\n" + "\n".join(dirs)
        
        return [TextContent(type="text", text=content)]

    # Start the server
    options = server.create_initialization_options()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, options, raise_exceptions=True)
