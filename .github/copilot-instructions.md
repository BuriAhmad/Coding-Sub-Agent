# Code Execution Agent - AI Developer Guide

## Project Overview
A LangChain-based coding agent powered by Google's Gemini API that solves tasks through programming. The agent writes code, executes it, debugs errors iteratively, and reports results concisely. Eventually serves as a tool for parent agents.

## Architecture

### Core Components
- **agent.py**: LangChain agent orchestration using `ChatGoogleGenerativeAI` and `AgentExecutor`
- **tools.py**: Five LangChain `StructuredTool` implementations (write_code, execute_code, read_file, list_directory, save_output)
- **tools_schema.json**: Tool definitions with parameters, types, and descriptions
- **system_prompt.txt**: Agent behavior instructions defining workflow, response format, and restrictions
- **config.py**: Centralized configuration using python-dotenv for environment variables

### Directory Structure
```
/workspace/              # Agent's sandboxed working directory
  ├── scripts/          # Generated code files
  ├── outputs/          # Results and processed data
  └── logs/             # Execution and operation logs
```

## Key Patterns & Conventions

### File Path Management
- **All paths must be absolute** - Never use relative paths in tool parameters
- **Sandbox enforcement** - Validate all file operations stay within `/workspace/` directory
- Use `pathlib.Path` for cross-platform path operations
- Tool parameters: `filepath` (singular) not `file_path`

### Tool Implementation Pattern
Each tool in tools.py must:
1. Return structured results (dict or string, not exceptions as results)
2. Validate inputs (path within workspace, file exists, etc.)
3. Log to `/workspace/logs/tool_operations.log` with format: `TIMESTAMP | TOOL_NAME | ACTION | DETAILS | STATUS`
4. Create parent directories automatically with `Path.mkdir(parents=True, exist_ok=True)`
5. Be wrapped as LangChain `StructuredTool` with schema from tools_schema.json

### Error Handling Strategy
- **Tool-level**: Catch exceptions, return error messages as tool results (don't raise)
- **Execution errors**: Let agent see stderr in execute_code result for debugging
- **Agent retry logic**: Max 3 attempts with iterative debugging (read error → fix code → re-execute)
- **Timeouts**: Default 30s, max 60s per execution to prevent infinite loops

### Agent Response Format
Agent must return concise responses with:
1. Brief 2-3 sentence summary of what was accomplished
2. List of created files with short descriptions (using absolute paths)
3. Key results or findings (numbers, outcomes)
4. Pointers to output files for details

Example: "Analysis complete. Processed 1,247 rows from input data.\n\nCreated files:\n- /workspace/scripts/data_processor.py - Main processing script\n- /workspace/outputs/results.csv - Cleaned dataset\n\nFound 87% valid entries. See results.csv for details."

## Development Workflow

### Implementation Order
1. **tools.py first**: Implement and unit test each tool independently (mock file system in tests)
2. **config.py**: Load environment variables from .env (GEMINI_API_KEY required)
3. **agent.py**: Wire up LangChain agent with tools and system prompt
4. **CLI interface**: Interactive mode and single-task execution

### Testing Approach
- Mock LLM responses using LangChain's testing utilities to avoid API costs
- Unit test each tool function with various inputs and edge cases
- Integration tests for full agent workflows (task → code → execute → result)
- Test error scenarios: syntax errors, timeout, file not found, permission denied

### Security Constraints
- **Workspace isolation**: Reject any filepath outside `/workspace/` (check for `..` and absolute paths)
- **Execution limits**: Enforce timeouts, no system-level modifications
- **No network access**: Executed code should not make external requests (enforce in future)
- **Language whitelist**: Only python, bash, node, javascript allowed

## Configuration

### Environment Variables (.env)
```
GEMINI_API_KEY=required
WORKSPACE_DIR=/workspace/
MODEL_NAME=gemini-1.5-pro  # or gemini-1.5-flash for faster/cheaper
TEMPERATURE=0.1            # Low for deterministic coding
MAX_RETRIES=3
DEFAULT_TIMEOUT=30
MAX_TIMEOUT=60
LOG_LEVEL=INFO
```

### LangChain Setup
- Use `create_tool_calling_agent` (not ReAct or conversational agents)
- Set `max_iterations` on AgentExecutor to prevent infinite loops
- Enable `verbose=True` during development for debugging
- Temperature 0.1 for more consistent code generation

## Common Pitfalls

1. **Path validation**: Always check `filepath.startswith('/workspace/')` before file operations
2. **Tool returns**: Return execution results as dict/string, not raised exceptions
3. **Directory creation**: Create parent dirs before writing files
4. **Subprocess execution**: Use `subprocess.run()` with `capture_output=True`, `timeout=`, and `text=True`
5. **System prompt loading**: Read from file, not hardcoded - enables easy iteration
6. **Log rotation**: Implement when logs exceed 10MB to prevent disk issues

## Example Tool Implementation Pattern

```python
def execute_code(filepath: str, language: str = "python", timeout: int = 30) -> dict:
    """Execute code and return structured results."""
    # Validate
    if not Path(filepath).exists():
        return {"error": "File not found", "exit_code": -1}
    
    # Execute
    try:
        result = subprocess.run(
            [language, filepath],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd="/workspace/"
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
            "execution_time": elapsed
        }
    except subprocess.TimeoutExpired:
        return {"error": "Execution timeout", "exit_code": -1}
```

## References
- [PROJECT_SPEC.md](../PROJECT_SPEC.md): Complete specification with detailed requirements
- LangChain Tool Calling: https://python.langchain.com/docs/modules/agents/agent_types/tool_calling
- Gemini API: https://ai.google.dev/docs
