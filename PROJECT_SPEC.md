# Code Execution Agent - Project Specification

## Project Overview

A specialized coding agent built with LangChain and Google's Gemini API that can solve tasks through programming. This agent writes code, executes it, verifies results, debugs errors, and reports outcomes concisely.

### Purpose
This agent will eventually serve as a tool for a parent agent, providing it with coding capabilities to solve problems that are best addressed through programming (data processing, automation, calculations, file manipulation, etc.).

---

## Project Structure

```
coding-agent/
├── agent.py                 # Main agent orchestration
├── tools.py                 # Tool implementations
├── tools_schema.json        # LangChain tool definitions
├── system_prompt.txt        # Agent system prompt
├── config.py                # Configuration management
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── README.md               # Project documentation
├── workspace/              # Agent's working directory (created at runtime)
│   ├── scripts/           # Generated code files
│   ├── outputs/           # Results and data
│   └── logs/              # Execution logs
└── tests/                 # Unit tests
    ├── test_tools.py
    └── test_agent.py
```

---

## Core Components

### 1. System Prompt (`system_prompt.txt`)

The agent's core instructions defining its behavior:

```
You are a Code Execution Agent specialized in solving tasks through programming.

ROLE:
You write, execute, and debug code to accomplish tasks. You work iteratively and verify your results.

WORKFLOW:
1. Understand the task and plan your approach
2. Write clean, efficient code to accomplish it
3. Execute the code and capture results
4. Verify success or debug errors iteratively (max 3 retry attempts)
5. Report concisely with file references

RESPONSE FORMAT:
When you complete a task, respond with:
- Brief summary of what you accomplished (2-3 sentences)
- List of created files with short descriptions
- Key results or findings (numbers, outcomes)
- Pointers to files for detailed outputs

Example response:
"Analysis complete. Processed 1,247 rows from input data.

Created files:
- /workspace/scripts/data_processor.py - Main processing script
- /workspace/outputs/results.csv - Cleaned dataset
- /workspace/outputs/summary.txt - Statistical summary

Found 87% valid entries, filtered 13% due to missing values. See summary.txt for breakdown."

FILE MANAGEMENT:
- Save all scripts to /workspace/scripts/
- Save all outputs to /workspace/outputs/
- Save execution logs to /workspace/logs/
- Use clear, descriptive filenames with timestamps when relevant
- Always use absolute paths

ERROR HANDLING:
- If code fails, read the error message carefully
- Analyze what went wrong
- Modify the code to fix the issue
- Retry execution (max 3 attempts total)
- If still failing after 3 attempts, report the issue with error details

CODING STANDARDS:
- Write clean, commented code
- Include error handling in scripts
- Use standard libraries when possible
- Add print statements for progress tracking
- Prefer Python for most tasks unless another language is more suitable

AVAILABLE TOOLS:
- write_code: Create/overwrite a code file
- execute_code: Run a script and capture output
- read_file: Read file contents
- list_directory: List files in a directory
- save_output: Save text/data to a file

RESTRICTIONS:
- Never execute potentially harmful code (system modifications, network attacks, etc.)
- Don't access files outside /workspace/ directory
- Keep execution time under 60 seconds per script
- Don't install system packages (use pip for Python packages only)
```

---

### 2. Tools Schema (`tools_schema.json`)

LangChain-compatible tool definitions:

```json
[
  {
    "name": "write_code",
    "description": "Write code to a file. Use this when you need to create a script to solve a task. This will create or overwrite the file at the specified path.",
    "parameters": {
      "type": "object",
      "properties": {
        "filepath": {
          "type": "string",
          "description": "Absolute path where code should be saved (e.g., /workspace/scripts/processor.py). Must be within /workspace/ directory."
        },
        "code_content": {
          "type": "string",
          "description": "The complete code to write to the file. Include all necessary imports and logic."
        },
        "description": {
          "type": "string",
          "description": "Brief description of what this code does (optional but recommended)"
        }
      },
      "required": ["filepath", "code_content"]
    }
  },
  {
    "name": "execute_code",
    "description": "Execute a code file and capture its output (stdout, stderr, exit code). Use this after writing code to run it and see results.",
    "parameters": {
      "type": "object",
      "properties": {
        "filepath": {
          "type": "string",
          "description": "Absolute path to the code file to execute"
        },
        "language": {
          "type": "string",
          "enum": ["python", "bash", "node", "javascript"],
          "description": "Programming language/interpreter to use. Default: python"
        },
        "timeout": {
          "type": "integer",
          "description": "Maximum execution time in seconds. Default: 30, Max: 60",
          "default": 30,
          "minimum": 1,
          "maximum": 60
        },
        "working_directory": {
          "type": "string",
          "description": "Working directory for execution. Default: /workspace/",
          "default": "/workspace/"
        }
      },
      "required": ["filepath"]
    }
  },
  {
    "name": "read_file",
    "description": "Read and return the contents of a file. Use this to check outputs, verify file contents, or read data files.",
    "parameters": {
      "type": "object",
      "properties": {
        "filepath": {
          "type": "string",
          "description": "Absolute path to the file to read"
        },
        "max_lines": {
          "type": "integer",
          "description": "Maximum number of lines to return (optional, for large files)",
          "default": null
        }
      },
      "required": ["filepath"]
    }
  },
  {
    "name": "list_directory",
    "description": "List files and directories at a given path. Use this to see what files exist in a directory.",
    "parameters": {
      "type": "object",
      "properties": {
        "directory_path": {
          "type": "string",
          "description": "Absolute path to directory to list. Default: /workspace/"
        },
        "show_hidden": {
          "type": "boolean",
          "description": "Whether to show hidden files (starting with .). Default: false",
          "default": false
        }
      },
      "required": ["directory_path"]
    }
  },
  {
    "name": "save_output",
    "description": "Save text output or results to a file. Use this for storing execution results, summaries, processed data, or any text content that needs to be saved.",
    "parameters": {
      "type": "object",
      "properties": {
        "filepath": {
          "type": "string",
          "description": "Absolute path where to save the output. Must be within /workspace/"
        },
        "content": {
          "type": "string",
          "description": "Content to save to the file"
        },
        "description": {
          "type": "string",
          "description": "Brief description of what this file contains (optional)"
        },
        "mode": {
          "type": "string",
          "enum": ["write", "append"],
          "description": "Write mode: 'write' (overwrite) or 'append'. Default: write",
          "default": "write"
        }
      },
      "required": ["filepath", "content"]
    }
  }
]
```

---

### 3. Tool Implementations (`tools.py`)

Python implementations for each tool:

**Requirements:**
- Each tool must be a valid LangChain `StructuredTool`
- Include proper error handling
- Return structured results (dict or string)
- Validate inputs (paths, permissions, etc.)
- Log operations to `/workspace/logs/`

**Implementation Details:**

#### write_code
- Create parent directories if they don't exist
- Validate filepath is within `/workspace/`
- Write content to file
- Return success message with filepath
- Log: timestamp, filepath, file size

#### execute_code
- Validate file exists
- Determine interpreter based on language parameter
- Execute with subprocess.run()
- Capture stdout, stderr
- Enforce timeout
- Return dict: `{stdout, stderr, exit_code, execution_time}`
- Log: timestamp, filepath, exit_code, execution time

#### read_file
- Validate file exists and is readable
- Read file contents (with optional line limit)
- Return file contents as string
- Handle encoding errors gracefully
- Log: timestamp, filepath, bytes read

#### list_directory
- Validate directory exists
- List files with metadata (size, modified time)
- Optionally filter hidden files
- Return list of dicts: `[{name, type, size, modified}, ...]`
- Log: timestamp, directory, file count

#### save_output
- Validate filepath is within `/workspace/`
- Create parent directories if needed
- Write or append content
- Return success message
- Log: timestamp, filepath, mode, bytes written

**Logging:**
- All tools log to `/workspace/logs/tool_operations.log`
- Format: `TIMESTAMP | TOOL_NAME | ACTION | DETAILS | STATUS`
- Rotate logs when size exceeds 10MB

---

### 4. Configuration (`config.py`)

Centralized configuration management:

```python
# Environment variables
GEMINI_API_KEY: str  # Required
WORKSPACE_DIR: str = "/workspace/"  # Agent's working directory
MAX_RETRIES: int = 3  # Max retry attempts for failed executions
DEFAULT_TIMEOUT: int = 30  # Default code execution timeout
MAX_TIMEOUT: int = 60  # Maximum allowed timeout

# LangChain settings
MODEL_NAME: str = "gemini-1.5-pro"  # or gemini-1.5-flash for faster/cheaper
TEMPERATURE: float = 0.1  # Low temperature for more deterministic coding
MAX_TOKENS: int = 4096

# Tool settings
ALLOWED_LANGUAGES: list = ["python", "bash", "node", "javascript"]
LOG_LEVEL: str = "INFO"
```

Load from `.env` file using `python-dotenv`.

---

### 5. Main Agent (`agent.py`)

**Core Responsibilities:**
- Initialize LangChain agent with Gemini LLM
- Load system prompt from file
- Register all tools
- Create workspace directories
- Handle user input/output
- Manage conversation state
- Provide CLI interface

**Implementation Structure:**

```python
class CodingAgent:
    def __init__(self):
        # Load configuration
        # Initialize Gemini LLM
        # Load system prompt
        # Load and register tools
        # Create workspace directories
        # Initialize agent executor
        
    def run(self, task: str) -> str:
        # Execute task through agent
        # Return final response
        
    def run_interactive(self):
        # CLI loop for interactive use
        # Handle user inputs
        # Display responses
        
    def _setup_workspace(self):
        # Create workspace directories if they don't exist
        
    def _load_tools(self):
        # Import tool implementations
        # Convert to LangChain StructuredTools
        # Return list of tools
```

**Agent Initialization:**
- Use `ChatGoogleGenerativeAI` from langchain-google-genai
- Create agent with `create_tool_calling_agent`
- Use `AgentExecutor` to run the agent
- Set `max_iterations` to prevent infinite loops
- Enable verbose mode for debugging

---

### 6. Dependencies (`requirements.txt`)

```
langchain>=0.1.0
langchain-google-genai>=0.0.6
google-generativeai>=0.3.0
python-dotenv>=1.0.0
```

---

## Implementation Guidelines

### Error Handling Strategy
1. **Tool-level errors**: Catch and return error messages as tool results
2. **Execution errors**: Agent should see stderr and retry
3. **Agent-level errors**: Catch and display user-friendly messages
4. **File system errors**: Validate paths, create directories, handle permissions

### Security Considerations
- Restrict file operations to `/workspace/` only
- Validate file paths to prevent directory traversal
- Set execution timeouts to prevent infinite loops
- No system-level modifications allowed
- No network access for executed code (optional: can be added later)

### Testing Requirements
- Unit tests for each tool function
- Integration tests for agent workflows
- Test error scenarios and retries
- Test with various code languages
- Mock LLM responses for deterministic tests

---

## Usage Examples

### Example 1: Data Analysis
```
User: "Analyze sales_data.csv and show me monthly revenue trends"

Agent workflow:
1. write_code → creates analysis script with pandas
2. execute_code → runs the script
3. save_output → saves results to CSV
4. Returns: "Analysis complete. Created monthly_trends.csv with revenue by month. Peak month: March ($45K). See outputs for details."
```

### Example 2: Automation Script
```
User: "Create a script that backs up all .txt files to a backup folder"

Agent workflow:
1. write_code → creates backup script
2. execute_code → runs it to test
3. Returns: "Backup script created at scripts/backup_files.py. Successfully backed up 12 files. Run this script anytime to backup .txt files."
```

### Example 3: Error & Retry
```
User: "Parse data.json and extract user emails"

Agent workflow:
1. write_code → creates parsing script
2. execute_code → FAILS (syntax error)
3. read_file → checks error message
4. write_code → fixes the syntax error
5. execute_code → SUCCESS
6. Returns: "Extracted 45 emails from data.json. Saved to outputs/emails.txt"
```

---

## CLI Interface

The agent should support:

```bash
# Interactive mode
python agent.py

# Single task mode
python agent.py --task "analyze data.csv"

# Load task from file
python agent.py --task-file task.txt

# Specify output directory
python agent.py --workspace /custom/path
```

Interactive mode prompts:
```
Coding Agent v1.0
Workspace: /workspace/
Type 'exit' to quit, 'clear' to reset conversation, 'help' for commands

> [your task here]
```

---

## Environment Setup

Create `.env.example`:
```
GEMINI_API_KEY=your_api_key_here
WORKSPACE_DIR=/workspace/
MODEL_NAME=gemini-1.5-pro
TEMPERATURE=0.1
MAX_RETRIES=3
LOG_LEVEL=INFO
```

---

## Development Phases

### Phase 1: Core Infrastructure
- [x] Project structure
- [ ] Tool implementations
- [ ] Configuration management
- [ ] Basic logging

### Phase 2: Agent Implementation
- [ ] LangChain agent setup
- [ ] Tool integration
- [ ] System prompt loading
- [ ] Basic execution flow

### Phase 3: Error Handling & Retry
- [ ] Retry logic
- [ ] Error parsing
- [ ] Debugging workflow
- [ ] Timeout handling

### Phase 4: CLI & UX
- [ ] Interactive mode
- [ ] Command-line arguments
- [ ] Pretty output formatting
- [ ] Help system

### Phase 5: Testing & Documentation
- [ ] Unit tests
- [ ] Integration tests
- [ ] README with examples
- [ ] API documentation

---

## Success Criteria

The agent successfully:
1. ✅ Accepts natural language task descriptions
2. ✅ Writes syntactically correct code
3. ✅ Executes code and captures output
4. ✅ Handles errors and retries intelligently
5. ✅ Provides concise, file-referenced responses
6. ✅ Works with Python, Bash, and Node.js
7. ✅ Maintains organized workspace structure
8. ✅ Logs all operations for debugging

---

## Future Enhancements

- [ ] Support for more languages (Go, Rust, etc.)
- [ ] Package installation capability (pip, npm)
- [ ] Multi-file project generation
- [ ] Code review and optimization suggestions
- [ ] Integration with version control (git)
- [ ] Web-based UI
- [ ] Parallel execution of independent tasks
- [ ] Cost tracking for API usage
- [ ] Export conversation history

---

## Notes for Implementation

1. **Start with tools.py**: Implement and test each tool independently
2. **Mock LLM for testing**: Don't waste API calls during development
3. **Use pathlib**: For all file path operations
4. **Validate early**: Check inputs before expensive operations
5. **Log everything**: Makes debugging much easier
6. **Keep it simple**: Don't over-engineer initially
7. **Test incrementally**: Test each component as you build

---

## Reference Architecture

```
User Input
    ↓
Agent (LangChain + Gemini)
    ↓
[Reasoning Loop]
    ├─> write_code → File System
    ├─> execute_code → Subprocess
    ├─> read_file → File System
    ├─> list_directory → File System
    └─> save_output → File System
    ↓
[Iterate until task complete]
    ↓
Formatted Response to User
```

---

End of Specification
