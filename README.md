# 🤖 Coding Sub-Agent

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3+-green.svg)](https://python.langchain.com/)
[![Gemini API](https://img.shields.io/badge/Gemini-API-orange.svg)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An autonomous coding agent built with **LangChain** and **Google Gemini** that writes, executes, and debugs code to solve tasks. Designed as a **pluggable sub-agent** — a tool that other AI agents can call when they need to run code.

---

## What It Does

This agent receives a natural-language task, then autonomously:

1. **Plans** an approach to solve it
2. **Writes** clean, executable code (Python, Bash, or Node.js)
3. **Runs** the code in a sandboxed workspace
4. **Debugs** failures iteratively (up to 3 retries)
5. **Reports** results concisely with file references

It handles the entire code lifecycle so the calling agent (or user) never touches code directly.

## Why It Exists

In multi-agent systems, a general-purpose LLM often needs to *compute* something — run a statistical analysis, transform a dataset, solve an optimization problem. Instead of hoping the LLM can do math in its head, you delegate to a **coding sub-agent** that actually executes code and returns verified results.

**Use cases include:**
- Statistical computations (means, standard deviations, normalization)
- Business optimization (resource allocation, scheduling, queuing theory)
- Data processing and transformation
- File manipulation and automation
- Any task better solved with code than prose

---

## Architecture

```
User / Parent Agent
        │
        ▼
┌─────────────────────────────┐
│     CodingAgent (agent.py)  │  LangChain AgentExecutor + Gemini LLM
│                             │
│  System Prompt ◄── system_prompt.txt
│  Config        ◄── config.py / .env
│                             │
│  ┌─────────────────────┐   │
│  │   Tool Belt          │   │
│  │  • write_code        │   │
│  │  • execute_code      │   │
│  │  • read_file         │   │
│  │  • list_directory    │   │
│  │  • save_output       │   │
│  └────────┬────────────┘   │
└───────────┼────────────────┘
            │
            ▼
    workspace/          ← sandboxed directory
    ├── scripts/        ← generated code
    ├── outputs/        ← results & data
    └── logs/           ← operation logs
```

The agent uses LangChain's `create_tool_calling_agent` with an `AgentExecutor` loop. Gemini generates tool calls, the executor dispatches them, and the agent iterates until the task is complete or retries are exhausted.

### Core Files

| File | Purpose |
|------|---------|
| `agent.py` | Agent orchestration — LLM init, prompt loading, CLI interface |
| `tools.py` | Five LangChain `StructuredTool` implementations with Pydantic schemas |
| `config.py` | Centralized configuration from `.env` with validation |
| `system_prompt.txt` | Agent behavior instructions (workflow, response format, restrictions) |
| `clean_agent.py` | Wrapper that suppresses library warnings for clean output |

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/BuriAhmad/Coding-Sub-Agent.git
cd Coding-Sub-Agent

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your Gemini API key:
#   GEMINI_API_KEY=your_key_here
```

> Get a free API key at [ai.google.dev](https://ai.google.dev/)

### 3. Run

```bash
# Interactive mode
python clean_agent.py

# Single task
python clean_agent.py --task "Calculate the standard deviation of [12, 45, 67, 23, 89, 34]"

# Verbose mode (see agent reasoning)
python clean_agent.py --task "Normalize this data using min-max scaling: [5, 2, 1, 7, 10]" --verbose

# Task from file
python clean_agent.py --task-file examples/statistical_analysis.txt
```

### 4. Verify setup

```bash
python verify_setup.py
```

---

## Example Use Cases

### Statistical Analysis

```
> Compute the mean, median, standard deviation, and quartiles for this dataset:
  [23, 45, 12, 67, 34, 89, 56, 78, 11, 43, 65, 32, 90, 21, 54]
```

The agent writes a Python script, executes it, and returns:
```
Analysis complete. Processed 15 data points.

Created files:
- workspace/scripts/stats_analysis.py — Computation script
- workspace/outputs/statistics_report.txt — Full results

Mean: 48.0 | Median: 45.0 | Std Dev: 25.1
Q1: 23.0 | Q3: 67.0
```

### Min-Max Normalization

```
> Apply min-max scaling to: [5, 2, 1, 7, 10, 5, 12, 12, 32, 56, 32]
```

### Business Optimization

```
> A call center receives 40 calls/hour. Each agent handles one call in 8 minutes.
  Using queuing theory (M/M/c model), find the minimum number of agents needed
  to keep average wait time under 2 minutes.
```

### Data Processing

```
> Generate a CSV file with 100 rows of synthetic employee data (name, department,
  salary, start_date). Then compute average salary by department.
```

> See the [`examples/`](examples/) folder for ready-to-use prompt files.

---

## Integration as a Sub-Agent

The primary use case is calling this agent from another agent:

```python
from agent import CodingAgent

coder = CodingAgent(verbose=False)
result = coder.run("Compute the Sharpe ratio for these monthly returns: [0.02, -0.01, 0.03, 0.015, -0.005]")
print(result)
```

### As a LangChain Tool

Wrap the entire agent as a tool for your parent agent:

```python
from langchain.tools import StructuredTool
from agent import CodingAgent

coding_agent = CodingAgent(verbose=False)

coding_tool = StructuredTool.from_function(
    func=coding_agent.run,
    name="execute_coding_task",
    description="Delegate coding tasks to a specialized agent that writes, executes, and debugs code.",
)

# Add to your parent agent's tool belt
parent_agent_tools = [coding_tool, ...]
```

---

## Configuration

All settings are managed through environment variables (`.env` file):

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *required* | Google Gemini API key |
| `MODEL_NAME` | `gemini-2.0-flash` | Gemini model to use |
| `WORKSPACE_DIR` | `./workspace` | Sandboxed working directory |
| `TEMPERATURE` | `0.1` | LLM temperature (lower = more deterministic) |
| `MAX_RETRIES` | `3` | Retry attempts for failed code |
| `DEFAULT_TIMEOUT` | `30` | Code execution timeout (seconds) |
| `MAX_TIMEOUT` | `60` | Maximum allowed timeout |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## Tools

The agent has access to five sandboxed tools:

| Tool | Description |
|------|-------------|
| `write_code` | Write code to a file in the workspace |
| `execute_code` | Run a script (Python/Bash/Node.js) and capture stdout/stderr |
| `read_file` | Read file contents (with optional line limit) |
| `list_directory` | List files and metadata in a directory |
| `save_output` | Save text/data to a file (write or append) |

All file operations are restricted to the `workspace/` directory. Code execution enforces timeouts to prevent runaway processes.

---

## Tech Stack

- **[LangChain](https://python.langchain.com/)** — Agent framework and tool orchestration
- **[Google Gemini](https://ai.google.dev/)** — LLM for code generation and reasoning
- **[Pydantic](https://docs.pydantic.dev/)** — Input validation for tool schemas
- **Python `subprocess`** — Sandboxed code execution with timeout enforcement
- **Python `pathlib`** — Cross-platform file path management

---

## Security

| Constraint | Implementation |
|-----------|----------------|
| Workspace isolation | All file ops validated against `workspace/` root |
| Execution timeouts | `subprocess.run()` with configurable timeout (default 30s, max 60s) |
| Path traversal prevention | `Path.resolve()` + prefix check blocks `..` escapes |
| Language whitelist | Only `python`, `bash`, `node`, `javascript` allowed |

---

## Roadmap

- [ ] REST API wrapper (FastAPI) for microservice deployment
- [ ] Package auto-installation (`pip install` within sandbox)
- [ ] Multi-file project generation
- [ ] Streaming output for long-running tasks
- [ ] Docker containerization for stronger sandboxing
- [ ] Cost tracking for API usage

---

## Development

```bash
# Run tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=term-missing
```

See [`.github/copilot-instructions.md`](.github/copilot-instructions.md) for detailed development guidelines.

---

## License

[MIT](LICENSE)

---

Built with [LangChain](https://python.langchain.com/) and [Google Gemini](https://ai.google.dev/).
