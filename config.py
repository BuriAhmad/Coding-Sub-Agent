"""Centralized configuration for the Coding Sub-Agent.

Loads settings from environment variables (via .env file) and validates
them on import. All paths, timeouts, and LLM parameters are defined here.
"""

import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()

# Environment variables
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required")

# Workspace configuration
WORKSPACE_DIR: str = os.getenv("WORKSPACE_DIR", str(PROJECT_ROOT / "workspace"))
WORKSPACE_PATH = Path(WORKSPACE_DIR)

# Ensure workspace is absolute path
if not WORKSPACE_PATH.is_absolute():
    WORKSPACE_PATH = PROJECT_ROOT / WORKSPACE_PATH
    WORKSPACE_DIR = str(WORKSPACE_PATH)

# Retry and timeout settings
MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
DEFAULT_TIMEOUT: int = int(os.getenv("DEFAULT_TIMEOUT", "30"))
MAX_TIMEOUT: int = int(os.getenv("MAX_TIMEOUT", "60"))

# LangChain/LLM settings
MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-2.0-flash")
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))
MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))

# Tool settings
ALLOWED_LANGUAGES: List[str] = ["python", "bash", "node", "javascript"]

# Logging configuration
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: str = str(WORKSPACE_PATH / "logs" / "tool_operations.log")
MAX_LOG_SIZE_MB: int = 10

# System prompt file
SYSTEM_PROMPT_FILE: str = str(PROJECT_ROOT / "system_prompt.txt")

# Tools schema file
TOOLS_SCHEMA_FILE: str = str(PROJECT_ROOT / "tools_schema.json")


def validate_config() -> None:
    """Validate configuration settings."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is required")
    
    if MAX_RETRIES < 1:
        raise ValueError("MAX_RETRIES must be at least 1")
    
    if DEFAULT_TIMEOUT < 1 or DEFAULT_TIMEOUT > MAX_TIMEOUT:
        raise ValueError(f"DEFAULT_TIMEOUT must be between 1 and {MAX_TIMEOUT}")
    
    if TEMPERATURE < 0 or TEMPERATURE > 1:
        raise ValueError("TEMPERATURE must be between 0 and 1")
    
    # Create workspace directories if they don't exist
    (WORKSPACE_PATH / "scripts").mkdir(parents=True, exist_ok=True)
    (WORKSPACE_PATH / "outputs").mkdir(parents=True, exist_ok=True)
    (WORKSPACE_PATH / "logs").mkdir(parents=True, exist_ok=True)


# Validate on import
validate_config()
