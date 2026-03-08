"""Sandboxed tool implementations for the Coding Sub-Agent.

Each tool is a LangChain StructuredTool backed by a Pydantic input schema.
All file operations are validated against the workspace directory, and code
execution is timeout-enforced via subprocess.
"""

import os
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

from langchain.tools import StructuredTool
from pydantic import BaseModel, Field

import config


# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def _log_operation(tool_name: str, action: str, details: str, status: str) -> None:
    """Log tool operation to file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"{timestamp} | {tool_name} | {action} | {details} | {status}"
    logger.info(log_message)


def _validate_workspace_path(filepath: str) -> bool:
    """Validate that filepath is within workspace directory."""
    try:
        file_path = Path(filepath).resolve()
        workspace_path = Path(config.WORKSPACE_DIR).resolve()
        return str(file_path).startswith(str(workspace_path))
    except Exception:
        return False


# Tool 1: write_code
class WriteCodeInput(BaseModel):
    filepath: str = Field(description="Absolute path where code should be saved. Must be within /workspace/ directory.")
    code_content: str = Field(description="The complete code to write to the file.")
    description: Optional[str] = Field(default="", description="Brief description of what this code does.")


def write_code_func(filepath: str, code_content: str, description: str = "") -> str:
    """Write code to a file."""
    try:
        # Validate path is within workspace
        if not _validate_workspace_path(filepath):
            error_msg = f"Invalid path: {filepath} is outside workspace directory"
            _log_operation("write_code", "VALIDATE", filepath, "FAILED")
            return error_msg
        
        # Create parent directories if needed
        file_path = Path(filepath)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write content to file
        file_path.write_text(code_content, encoding='utf-8')
        file_size = file_path.stat().st_size
        
        # Log operation
        details = f"{filepath} | {file_size} bytes"
        if description:
            details += f" | {description}"
        _log_operation("write_code", "WRITE", details, "SUCCESS")
        
        return f"Successfully wrote code to {filepath} ({file_size} bytes)"
        
    except Exception as e:
        error_msg = f"Error writing code to {filepath}: {str(e)}"
        _log_operation("write_code", "WRITE", filepath, f"ERROR: {str(e)}")
        return error_msg


# Tool 2: execute_code
class ExecuteCodeInput(BaseModel):
    filepath: str = Field(description="Absolute path to the code file to execute.")
    language: str = Field(default="python", description="Programming language/interpreter to use.")
    timeout: int = Field(default=30, description="Maximum execution time in seconds.")
    working_directory: str = Field(default=config.WORKSPACE_DIR, description="Working directory for execution.")


def execute_code_func(
    filepath: str,
    language: str = "python",
    timeout: int = 30,
    working_directory: str = config.WORKSPACE_DIR
) -> Dict[str, Any]:
    """Execute a code file and capture output."""
    try:
        # Validate file exists
        file_path = Path(filepath)
        if not file_path.exists():
            error_result = {"error": "File not found", "exit_code": -1, "stdout": "", "stderr": ""}
            _log_operation("execute_code", "EXECUTE", filepath, "FAILED: File not found")
            return error_result
        
        # Validate language
        if language not in config.ALLOWED_LANGUAGES:
            error_result = {
                "error": f"Unsupported language: {language}",
                "exit_code": -1,
                "stdout": "",
                "stderr": ""
            }
            _log_operation("execute_code", "EXECUTE", filepath, f"FAILED: Invalid language {language}")
            return error_result
        
        # Enforce timeout limits
        if timeout < 1:
            timeout = config.DEFAULT_TIMEOUT
        if timeout > config.MAX_TIMEOUT:
            timeout = config.MAX_TIMEOUT
        
        # Determine command based on language
        if language == "python":
            cmd = ["python3", str(filepath)]
        elif language == "bash":
            cmd = ["bash", str(filepath)]
        elif language in ["node", "javascript"]:
            cmd = ["node", str(filepath)]
        else:
            cmd = [language, str(filepath)]
        
        # Execute with timeout
        start_time = time.time()
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=working_directory
            )
            execution_time = time.time() - start_time
            
            output = {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.returncode,
                "execution_time": round(execution_time, 2)
            }
            
            # Log operation
            status = "SUCCESS" if result.returncode == 0 else f"EXIT_CODE_{result.returncode}"
            details = f"{filepath} | {language} | {execution_time:.2f}s"
            _log_operation("execute_code", "EXECUTE", details, status)
            
            return output
            
        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            error_result = {
                "error": f"Execution timeout after {timeout}s",
                "exit_code": -1,
                "stdout": "",
                "stderr": f"Process exceeded timeout of {timeout} seconds",
                "execution_time": round(execution_time, 2)
            }
            _log_operation("execute_code", "EXECUTE", filepath, f"TIMEOUT: {timeout}s")
            return error_result
            
    except Exception as e:
        error_result = {
            "error": str(e),
            "exit_code": -1,
            "stdout": "",
            "stderr": str(e)
        }
        _log_operation("execute_code", "EXECUTE", filepath, f"ERROR: {str(e)}")
        return error_result


# Tool 3: read_file
class ReadFileInput(BaseModel):
    filepath: str = Field(description="Absolute path to the file to read.")
    max_lines: Optional[int] = Field(default=None, description="Maximum number of lines to return.")


def read_file_func(filepath: str, max_lines: Optional[int] = None) -> str:
    """Read and return file contents."""
    try:
        file_path = Path(filepath)
        
        # Validate file exists
        if not file_path.exists():
            error_msg = f"File not found: {filepath}"
            _log_operation("read_file", "READ", filepath, "FAILED: File not found")
            return error_msg
        
        # Validate file is readable
        if not file_path.is_file():
            error_msg = f"Not a file: {filepath}"
            _log_operation("read_file", "READ", filepath, "FAILED: Not a file")
            return error_msg
        
        # Read file content
        try:
            content = file_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            # Try with latin-1 encoding as fallback
            content = file_path.read_text(encoding='latin-1')
        
        # Limit lines if requested
        if max_lines is not None and max_lines > 0:
            lines = content.split('\n')
            if len(lines) > max_lines:
                content = '\n'.join(lines[:max_lines])
                content += f"\n... (truncated, showing {max_lines} of {len(lines)} lines)"
        
        bytes_read = len(content.encode('utf-8'))
        details = f"{filepath} | {bytes_read} bytes"
        _log_operation("read_file", "READ", details, "SUCCESS")
        
        return content
        
    except Exception as e:
        error_msg = f"Error reading file {filepath}: {str(e)}"
        _log_operation("read_file", "READ", filepath, f"ERROR: {str(e)}")
        return error_msg


# Tool 4: list_directory
class ListDirectoryInput(BaseModel):
    directory_path: str = Field(description="Absolute path to directory to list.")
    show_hidden: bool = Field(default=False, description="Whether to show hidden files.")


def list_directory_func(directory_path: str, show_hidden: bool = False) -> List[Dict[str, Any]]:
    """List files and directories at a given path."""
    try:
        dir_path = Path(directory_path)
        
        # Validate directory exists
        if not dir_path.exists():
            error_result = [{"error": f"Directory not found: {directory_path}"}]
            _log_operation("list_directory", "LIST", directory_path, "FAILED: Not found")
            return error_result
        
        if not dir_path.is_dir():
            error_result = [{"error": f"Not a directory: {directory_path}"}]
            _log_operation("list_directory", "LIST", directory_path, "FAILED: Not a directory")
            return error_result
        
        # List directory contents
        items = []
        for item in sorted(dir_path.iterdir()):
            # Skip hidden files if not requested
            if not show_hidden and item.name.startswith('.'):
                continue
            
            item_info = {
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else 0,
                "modified": datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            }
            items.append(item_info)
        
        # Log operation
        details = f"{directory_path} | {len(items)} items"
        _log_operation("list_directory", "LIST", details, "SUCCESS")
        
        return items
        
    except Exception as e:
        error_result = [{"error": f"Error listing directory {directory_path}: {str(e)}"}]
        _log_operation("list_directory", "LIST", directory_path, f"ERROR: {str(e)}")
        return error_result


# Tool 5: save_output
class SaveOutputInput(BaseModel):
    filepath: str = Field(description="Absolute path where to save the output. Must be within /workspace/")
    content: str = Field(description="Content to save to the file.")
    description: Optional[str] = Field(default="", description="Brief description of what this file contains.")
    mode: str = Field(default="write", description="Write mode: 'write' (overwrite) or 'append'.")


def save_output_func(filepath: str, content: str, description: str = "", mode: str = "write") -> str:
    """Save text output or results to a file."""
    try:
        # Validate path is within workspace
        if not _validate_workspace_path(filepath):
            error_msg = f"Invalid path: {filepath} is outside workspace directory"
            _log_operation("save_output", "SAVE", filepath, "FAILED: Invalid path")
            return error_msg
        
        # Validate mode
        if mode not in ["write", "append"]:
            error_msg = f"Invalid mode: {mode}. Must be 'write' or 'append'"
            _log_operation("save_output", "SAVE", filepath, f"FAILED: Invalid mode {mode}")
            return error_msg
        
        # Create parent directories if needed
        file_path = Path(filepath)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write or append content
        if mode == "write":
            file_path.write_text(content, encoding='utf-8')
        else:  # append
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(content)
        
        bytes_written = len(content.encode('utf-8'))
        
        # Log operation
        details = f"{filepath} | {mode} | {bytes_written} bytes"
        if description:
            details += f" | {description}"
        _log_operation("save_output", "SAVE", details, "SUCCESS")
        
        return f"Successfully saved output to {filepath} ({bytes_written} bytes, mode: {mode})"
        
    except Exception as e:
        error_msg = f"Error saving output to {filepath}: {str(e)}"
        _log_operation("save_output", "SAVE", filepath, f"ERROR: {str(e)}")
        return error_msg


# Create LangChain StructuredTools
write_code_tool = StructuredTool.from_function(
    func=write_code_func,
    name="write_code",
    description="Write code to a file. Use this when you need to create a script to solve a task. This will create or overwrite the file at the specified path.",
    args_schema=WriteCodeInput
)

execute_code_tool = StructuredTool.from_function(
    func=execute_code_func,
    name="execute_code",
    description="Execute a code file and capture its output (stdout, stderr, exit code). Use this after writing code to run it and see results.",
    args_schema=ExecuteCodeInput,
    return_direct=False
)

read_file_tool = StructuredTool.from_function(
    func=read_file_func,
    name="read_file",
    description="Read and return the contents of a file. Use this to check outputs, verify file contents, or read data files.",
    args_schema=ReadFileInput
)

list_directory_tool = StructuredTool.from_function(
    func=list_directory_func,
    name="list_directory",
    description="List files and directories at a given path. Use this to see what files exist in a directory.",
    args_schema=ListDirectoryInput
)

save_output_tool = StructuredTool.from_function(
    func=save_output_func,
    name="save_output",
    description="Save text output or results to a file. Use this for storing execution results, summaries, processed data, or any text content that needs to be saved.",
    args_schema=SaveOutputInput
)

# Export all tools
TOOLS = [
    write_code_tool,
    execute_code_tool,
    read_file_tool,
    list_directory_tool,
    save_output_tool
]
