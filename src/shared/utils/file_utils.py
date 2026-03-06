"""
File utility functions for MCP server.

Provides common file operations with proper error handling
and Windows path compatibility.
"""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Any, BinaryIO, Optional, TextIO, Union

from ..errors import FileSystemError


def ensure_directory_exists(path: Union[str, Path]) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path
    
    Returns:
        Path object for the directory
    
    Raises:
        FileSystemError: If directory cannot be created
    """
    try:
        path_obj = Path(path)
        path_obj.mkdir(parents=True, exist_ok=True)
        return path_obj
    except Exception as e:
        raise FileSystemError("create_directory", str(path), e)


def ensure_parent_exists(file_path: Union[str, Path]) -> Path:
    """
    Ensure the parent directory of a file exists.
    
    Args:
        file_path: File path
    
    Returns:
        Path object for the file
    """
    path = Path(file_path)
    if path.parent:
        ensure_directory_exists(path.parent)
    return path


def safe_write(
    file_path: Union[str, Path],
    content: Union[str, bytes],
    encoding: str = "utf-8",
    backup: bool = False,
) -> None:
    """
    Safely write content to a file with optional backup.
    
    Args:
        file_path: Path to write to
        content: Content to write (string or bytes)
        encoding: Encoding for text content
        backup: Whether to create a backup of existing file
    
    Raises:
        FileSystemError: If write fails
    """
    path = Path(file_path)
    
    # Create backup if requested and file exists
    backup_path = None
    if backup and path.exists():
        backup_path = path.with_suffix(f"{path.suffix}.backup")
        try:
            shutil.copy2(path, backup_path)
        except Exception as e:
            raise FileSystemError("create_backup", str(backup_path), e)
    
    try:
        # Ensure parent directory exists
        ensure_parent_exists(path)
        
        # Write content
        if isinstance(content, str):
            path.write_text(content, encoding=encoding)
        else:
            path.write_bytes(content)
        
        # If successful and we have a backup, remove the backup
        if backup_path and backup_path.exists():
            try:
                backup_path.unlink()
            except Exception:
                # Don't fail if backup removal fails
                pass
                
    except Exception as e:
        # If write failed and we have a backup, restore it
        if backup_path and backup_path.exists() and not path.exists():
            try:
                shutil.copy2(backup_path, path)
            except Exception:
                pass
        
        raise FileSystemError("write_file", str(path), e)


def safe_read(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    default: Optional[Union[str, bytes]] = None,
) -> Union[str, bytes]:
    """
    Safely read content from a file.
    
    Args:
        file_path: Path to read from
        encoding: Encoding for text content
        default: Default value if file doesn't exist
    
    Returns:
        File content as string or bytes
    
    Raises:
        FileSystemError: If read fails and no default provided
    """
    path = Path(file_path)
    
    if not path.exists():
        if default is not None:
            return default
        raise FileSystemError("read_file", str(path), FileNotFoundError(f"File not found: {path}"))
    
    try:
        # Try to read as text first
        if encoding:
            return path.read_text(encoding=encoding)
        else:
            return path.read_bytes()
    except UnicodeDecodeError:
        # If text decoding fails, read as binary
        return path.read_bytes()
    except Exception as e:
        raise FileSystemError("read_file", str(path), e)


def get_absolute_path(path: Union[str, Path], base_dir: Optional[Union[str, Path]] = None) -> Path:
    """
    Get absolute path, resolving relative paths against base directory.
    
    Args:
        path: Path to resolve
        base_dir: Base directory for relative paths (defaults to cwd)
    
    Returns:
        Absolute Path object
    """
    path_obj = Path(path)
    
    if not path_obj.is_absolute():
        if base_dir:
            base_path = Path(base_dir)
            if base_path.is_file():
                base_path = base_path.parent
            path_obj = base_path / path_obj
        else:
            path_obj = path_obj.resolve()
    
    return path_obj.absolute()


def find_file(
    filename: str,
    search_dirs: Optional[list[Union[str, Path]]] = None,
    recursive: bool = False,
) -> Optional[Path]:
    """
    Find a file in search directories.
    
    Args:
        filename: Name of file to find
        search_dirs: Directories to search (defaults to current directory)
        recursive: Whether to search recursively
    
    Returns:
        Path to found file or None if not found
    """
    if search_dirs is None:
        search_dirs = [Path.cwd()]
    
    for search_dir in search_dirs:
        search_path = Path(search_dir)
        
        if not search_path.exists():
            continue
        
        if recursive:
            for file_path in search_path.rglob(filename):
                if file_path.is_file():
                    return file_path
        else:
            file_path = search_path / filename
            if file_path.exists() and file_path.is_file():
                return file_path
    
    return None


def create_temp_file(
    content: Optional[Union[str, bytes]] = None,
    suffix: str = ".tmp",
    prefix: str = "mcp_",
    encoding: str = "utf-8",
) -> Path:
    """
    Create a temporary file with optional content.
    
    Args:
        content: Optional content to write to the file
        suffix: File suffix
        prefix: File prefix
        encoding: Encoding for text content
    
    Returns:
        Path to the temporary file
    """
    # Create temporary file
    fd, temp_path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    os.close(fd)
    
    # Write content if provided
    if content is not None:
        safe_write(temp_path, content, encoding)
    
    return Path(temp_path)


def normalize_path(path: Union[str, Path]) -> str:
    """
    Normalize a path for consistent comparison.
    
    Args:
        path: Path to normalize
    
    Returns:
        Normalized path string
    """
    return str(Path(path).resolve().absolute())


def path_exists(path: Union[str, Path]) -> bool:
    """
    Check if a path exists, with better error handling.
    
    Args:
        path: Path to check
    
    Returns:
        True if path exists, False otherwise
    """
    try:
        return Path(path).exists()
    except Exception:
        return False


def get_file_size(path: Union[str, Path]) -> int:
    """
    Get file size in bytes.
    
    Args:
        path: Path to file
    
    Returns:
        File size in bytes
    
    Raises:
        FileSystemError: If file doesn't exist or can't be accessed
    """
    file_path = Path(path)
    
    if not file_path.exists():
        raise FileSystemError("get_file_size", str(path), FileNotFoundError(f"File not found: {path}"))
    
    if not file_path.is_file():
        raise FileSystemError("get_file_size", str(path), ValueError(f"Not a file: {path}"))
    
    try:
        return file_path.stat().st_size
    except Exception as e:
        raise FileSystemError("get_file_size", str(path), e)