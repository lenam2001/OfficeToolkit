"""
Utility Handlers: Common Operations

Handler functions for file system and general utility operations.
"""

import os
import json

# Handler functions
def handle_list_directory(arguments: dict) -> str:
    """Handle list_directory tool call"""
    try:
        path = arguments["path"]
        if not os.path.exists(path):
            return json.dumps({"success": False, "error": f"Path not found: {path}"})
            
        items = []
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            is_dir = os.path.isdir(item_path)
            items.append({
                "name": item,
                "is_dir": is_dir,
                "size": os.path.getsize(item_path) if not is_dir else 0
            })
            
        return json.dumps(items, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})

def handle_read_file_content(arguments: dict) -> str:
    """Handle read_file_content tool call"""
    try:
        path = arguments["path"]
        if not os.path.exists(path):
            return json.dumps({"success": False, "error": f"File not found: {path}"})
            
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        return json.dumps({"content": content}, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})

def handle_write_file_content(arguments: dict) -> str:
    """Handle write_file_content tool call"""
    try:
        path = arguments["path"]
        content = arguments["content"]
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return json.dumps({"success": True, "message": f"File written: {path}"}, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})

# Map tool names to handlers
UTILITY_HANDLERS = {
    "list_directory": handle_list_directory,
    "read_file_content": handle_read_file_content,
    "write_file_content": handle_write_file_content
}

# Export
__all__ = ["UTILITY_HANDLERS"]