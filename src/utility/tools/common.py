"""
Utility Tools: Common Operations
=================================
File system and general utility operations
"""
from mcp.types import Tool

# Tool definitions for Utility tools
UTILITY_TOOLS = [
    Tool(
        name="list_directory",
        description="""List contents of a directory.

Args:
  path: Directory path
  
Returns:
  JSON with list of files and directories""",
        inputSchema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory path"}
            },
            "required": ["path"]
        }
    ),
    Tool(
        name="read_file_content",
        description="""Read content of a text file.

Args:
  path: File path
  
Returns:
  JSON with file content""",
        inputSchema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"}
            },
            "required": ["path"]
        }
    ),
    Tool(
        name="write_file_content",
        description="""Write content to a text file.

Args:
  path: File path
  content: Content to write
  
Returns:
  JSON with success status""",
        inputSchema={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"},
                "content": {"type": "string", "description": "Content to write"}
            },
            "required": ["path", "content"]
        }
    )
]

# Export for use in parent module
__all__ = ["UTILITY_TOOLS"]