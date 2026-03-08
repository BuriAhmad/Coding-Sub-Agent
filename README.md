# 🤖 Code Execution Agent

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3+-green.svg)](https://python.langchain.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A specialized autonomous coding agent built with LangChain and Google's Gemini API that solves tasks through programming. Designed as a **pluggable sub-agent** for larger agentic systems that require code execution capabilities.

## 🎯 Purpose

This agent serves as a **modular coding tool** for multi-agent systems. When your primary agent encounters tasks that require:
- Data processing and analysis
- File manipulation and automation
- Mathematical computations
- Script generation and execution

...it can delegate to this coding agent, which handles the entire code lifecycle: writing, executing, debugging, and reporting results.

## ✨ Features

- **🎨 Autonomous Code Generation**: Writes clean, efficient code to solve tasks
- **⚡ Multi-Language Execution**: Runs scripts in Python, Bash, Node.js, and JavaScript
- **🔄 Iterative Debugging**: Automatically retries failed executions (up to 3 attempts)
- **🔒 Sandboxed Workspace**: All operations confined to isolated workspace directory
- **📊 Comprehensive Logging**: Tracks all operations for debugging and auditing
- **💬 Multiple Interfaces**: Interactive CLI, single-task mode, and programmatic API
- **🧩 Plug-and-Play Design**: Easy integration into existing agentic frameworks

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
  - [Interactive Mode](#interactive-mode)
  - [Single Task Mode](#single-task-mode)
  - [Clean Output Mode](#clean-output-mode)
- [Integrating as a Sub-Agent](#-integrating-as-a-sub-agent)
- [Configuration](#-configuration)
- [Available Tools](#-available-tools)
- [Examples](#-examples)
- [Troubleshooting](#-troubleshooting)
- [Future Improvements](#-future-improvements)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/coding-agent.git
cd coding-agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Run the agent
python clean_agent.py --task "Calculate factorial of 10"
```

---

## 📁 Project Structure

```
coding-agent/
├── clean_agent.py           # Clean wrapper (recommended entry point)
├── agent.py                 # Main agent orchestration
├── tools.py                 # Tool implementations
├── config.py                # Configuration management
├── system_prompt.txt        # Agent behavior instructions
├── tools_schema.json        # LangChain tool definitions
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── .github/
│   └── copilot-instructions.md  # AI assistant guidelines
├── workspace/              # Agent's working directory (sandboxed)
│   ├── scripts/           # Generated code files
│   ├── outputs/           # Results and data
│   └── logs/              # Execution logs
└── tests/                 # Unit tests
    ├── test_tools.py
    └── test_agent.py
```

---

## 💻 Installation

### Prerequisites

- **Python 3.9+** (Python 3.10+ recommended for full library support)
- **Google Gemini API key** - [Get one free here](https://ai.google.dev/)

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/coding-agent.git
   cd coding-agent
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your credentials:
   ```env
   GEMINI_API_KEY=your_api_key_here
   MODEL_NAME=models/gemini-2.5-flash
   WORKSPACE_DIR=./workspace
   ```

5. **Verify installation**
   ```bash
   python verify_setup.py
   ```

---

## 🎮 Usage

### Interactive Mode

Launch the agent in conversational mode:

```bash
python clean_agent.py
```

Example session:
```
╔══════════════════════════════════════════════════════════╗
║           🤖 Coding Agent v1.0 (Clean Mode)             ║
╚══════════════════════════════════════════════════════════╝

> Analyze sales_data.csv and calculate monthly revenue

🤖 Agent: Let me help you with that...

[Agent writes code, executes it, and reports results]
```

### Single Task Mode

Execute a single task and exit:

```bash
python clean_agent.py --task "Parse data.json and extract all email addresses"
```

### Clean Output with Verbose Mode

See the agent's thinking process:

```bash
python clean_agent.py --task "Calculate fibonacci sequence" --verbose
```

### Task from File

Load complex tasks from a file:

```bash
python clean_agent.py --task-file instructions.txt
```

### Command Line Options

- `--task TEXT` - Execute a single task
- `--task-file PATH` - Load task from file  
- `--workspace PATH` - Custom workspace directory
- `--verbose` - Show agent's thinking process and tool usage

---

## 🔌 Integrating as a Sub-Agent

This agent is designed to be easily integrated into larger agentic systems. Here's how to use it as a sub-agent:

### Quick Integration

```python
from agent import CodingAgent

# Initialize the coding agent
coding_agent = CodingAgent(verbose=False)

# Use it in your main agent workflow
result = coding_agent.run("Analyze data.csv and find anomalies")
print(result)
```

### Integration Patterns

#### 1. **As a LangChain Tool**

Convert the entire agent into a LangChain tool for your primary agent:

```python
from langchain.tools import StructuredTool
from agent import CodingAgent
from pydantic import BaseModel, Field

class CodingTaskInput(BaseModel):
    task_description: str = Field(description="Detailed coding task to execute")

coding_agent = CodingAgent(verbose=False)

coding_tool = StructuredTool.from_function(
    func=coding_agent.run,
    name="execute_coding_task",
    description="Delegate coding tasks to a specialized agent that writes, executes, and debugs code. Use this for data processing, file manipulation, calculations, or any task requiring programming.",
    args_schema=CodingTaskInput
)

# Add to your main agent's tools
main_agent_tools = [coding_tool, other_tool_1, other_tool_2]
```

#### 2. **As a Standalone Service**

Run as a separate service that your main agent can call:

```python
# In your main agent system:
import requests

def delegate_to_coding_agent(task: str) -> str:
    """Send coding tasks to the coding agent service."""
    response = requests.post(
        "http://localhost:8000/execute",
        json={"task": task}
    )
    return response.json()["result"]
```

#### 3. **Direct Module Import**

For tighter integration, import and use directly:

```python
from agent import CodingAgent
import config as coding_config

# Configure workspace for your system
coding_config.WORKSPACE_DIR = "/path/to/your/workspace"

# Initialize agent
coder = CodingAgent(verbose=False)

# Use in your workflow
def process_data_task(data_file: str):
    task = f"Analyze {data_file} and generate summary statistics"
    result = coder.run(task)
    return result
```

### Customization Points

To adapt this agent for your system:

1. **Modify `system_prompt.txt`** - Adjust behavior and output format
2. **Update `config.py`** - Change workspace location, timeouts, model settings
3. **Extend `tools.py`** - Add new tools specific to your domain
4. **Custom logging** - Modify logging in `tools.py` to integrate with your system

### Example: Integration with AutoGPT-style Agent

```python
class MyMainAgent:
    def __init__(self):
        self.coding_agent = CodingAgent(verbose=False)
        self.other_tools = [...]
    
    def execute_command(self, command: str, args: dict):
        if command == "write_code":
            return self.coding_agent.run(args["task"])
        elif command == "analyze_data":
            task = f"Analyze {args['file']} for {args['goal']}"
            return self.coding_agent.run(task)
        # ... other commands
```

### API Wrapper (Future Enhancement)

For microservice architecture:

```python
from fastapi import FastAPI
from agent import CodingAgent

app = FastAPI()
agent = CodingAgent()

@app.post("/execute")
async def execute_task(task: str):
    result = agent.run(task)
    return {"result": result}
```

---

## 🧰 Available Tools

The agent has access to 5 specialized tools:

| Tool | Description | Use Case |
|------|-------------|----------|
| **write_code** | Create or overwrite code files | Generate scripts, create programs |
| **execute_code** | Run scripts and capture output | Test code, process data |
| **read_file** | Read file contents | Analyze data, verify results |
| **list_directory** | List files in a directory | Explore workspace, find files |
| **save_output** | Save text output or results | Store results, create reports |

---

## 📚 Examples

### Example 1: Data Processing

```bash
python clean_agent.py --task "Process customer_data.csv and remove duplicate entries"
```

**Agent Output:**
```
✅ Task completed successfully!

Created files:
- workspace/scripts/deduplicator.py
- workspace/outputs/cleaned_data.csv

Results: Removed 23 duplicates from 150 entries (15.3%)
```

### Example 2: Min-Max Normalization

```bash
python clean_agent.py --task "Apply min-max scaling to: [5, 2, 1, 7, 10, 5, 12, 12, 32, 56, 32]"
```

**Agent Output:**
```
✅ Analysis complete!

Created files:
- workspace/scripts/min_max_scaler.py

Results:
- Minimum value: 1
- Maximum value: 56
- Normalized data saved to workspace/outputs/scaled_values.txt
```

### Example 3: Automation Script

```bash
python clean_agent.py --task "Create a script that backs up all .txt files to a backup folder"
```

### Example 4: Data Analysis

```bash
python clean_agent.py --task "Calculate fibonacci sequence up to 100"
```

---

## ⚙️ Configuration

### Environment Variables

Configure the agent by editing `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | *required* | Your Google Gemini API key |
| `WORKSPACE_DIR` | `./workspace` | Agent's working directory |
| `MODEL_NAME` | `models/gemini-2.5-flash` | LLM model to use |
| `TEMPERATURE` | `0.1` | Model temperature (0-1, lower = more deterministic) |
| `MAX_RETRIES` | `3` | Max retry attempts for failed code |
| `DEFAULT_TIMEOUT` | `30` | Default execution timeout (seconds) |
| `MAX_TIMEOUT` | `60` | Maximum execution timeout (seconds) |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

### Recommended Models

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| `models/gemini-2.5-flash` | ⚡⚡⚡ | 💰 | Quick tasks, high throughput |
| `gemini-1.5-pro` | ⚡⚡ | 💰💰 | Complex reasoning, debugging |
| `gemini-1.5-flash` | ⚡⚡⚡ | 💰 | Balance of speed and capability |

### Workspace Organization

All agent operations are sandboxed within the workspace:

```
workspace/
├── scripts/        # Generated code files (.py, .js, .sh)
├── outputs/        # Results, processed data, reports
└── logs/           # Operation logs and execution history
    └── tool_operations.log
```

---

## 🔒 Security

The agent enforces several security constraints:

| Feature | Status | Description |
|---------|--------|-------------|
| Workspace Isolation | ✅ Enabled | All file ops restricted to workspace |
| Execution Timeouts | ✅ Enabled | Prevents infinite loops (30s default) |
| Path Validation | ✅ Enabled | Blocks directory traversal attacks |
| System Modifications | ✅ Blocked | No access to system-level commands |
| Network Access | ⚠️ Planned | Will restrict external connections |

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY is required"

**Solution:**
```bash
cp .env.example .env
# Edit .env and add: GEMINI_API_KEY=your_key_here
```

### Rate Limit Errors (429)

**Problem:** Free tier has 5 requests/minute limit

**Solutions:**
- Wait 60 seconds between runs
- Upgrade to paid plan for higher limits
- Use `gemini-1.5-flash` instead of `gemini-2.5-flash`

### Library Warnings (Python 3.9)

**Problem:** Deprecation warnings from Google libraries

**Solution:** Use Python 3.10+ for best experience:
```bash
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Messy Terminal Output

**Solution:** Use `clean_agent.py` instead of `agent.py`:
```bash
python clean_agent.py --task "your task"
```

### Execution Timeout Errors

**Solution:** Increase timeout in `.env`:
```env
DEFAULT_TIMEOUT=60
MAX_TIMEOUT=120
```

### "Module not found" Errors

**Solution:**
```bash
source venv/bin/activate  # Activate virtual environment
pip install -r requirements.txt
```

### Agent Not Responding

**Solution:** Run with verbose mode to see details:
```bash
python clean_agent.py --task "your task" --verbose
```

---

## 🚀 Future Improvements

### Planned Features

#### 1. **Extended Language Support**
- [ ] Go, Rust, Ruby, Java execution
- [ ] Dockerfile generation and containerization
- [ ] SQL query generation and execution

#### 2. **Package Management**
- [ ] Auto-install Python packages (`pip install`)
- [ ] Auto-install Node packages (`npm install`)
- [ ] Virtual environment creation per task

#### 3. **Enhanced Capabilities**
- [ ] Multi-file project generation
- [ ] Code review and optimization suggestions
- [ ] Git integration (commit, push generated code)
- [ ] Test generation for created scripts
- [ ] Performance profiling and benchmarking

#### 4. **Better Integration**
- [ ] RESTful API wrapper (FastAPI)
- [ ] WebSocket support for real-time streaming
- [ ] gRPC interface for microservices
- [ ] Docker container deployment
- [ ] Kubernetes deployment manifests

#### 5. **Improved Observability**
- [ ] Web-based UI for monitoring
- [ ] Cost tracking for API usage
- [ ] Execution history and replay
- [ ] Performance metrics dashboard
- [ ] Export conversation history

#### 6. **Advanced Features**
- [ ] Parallel execution of independent tasks
- [ ] Streaming output for long-running tasks
- [ ] Custom tool registration API
- [ ] Plugin system for extensibility
- [ ] Multi-agent collaboration

### Making it Production-Ready

#### Steps to Integrate into Your Agentic System

**1. Create a Service Wrapper**

```python
# coding_service.py
from fastapi import FastAPI, BackgroundTasks
from agent import CodingAgent
import uuid

app = FastAPI()
agent = CodingAgent(verbose=False)
tasks = {}

@app.post("/task")
async def create_task(task_description: str, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    background_tasks.add_task(execute_task, task_id, task_description)
    return {"task_id": task_id, "status": "queued"}

@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    return tasks.get(task_id, {"error": "Task not found"})

def execute_task(task_id: str, description: str):
    tasks[task_id] = {"status": "running"}
    try:
        result = agent.run(description)
        tasks[task_id] = {"status": "completed", "result": result}
    except Exception as e:
        tasks[task_id] = {"status": "failed", "error": str(e)}
```

**2. Add to LangChain Ecosystem**

```python
from langchain.tools import StructuredTool
from agent import CodingAgent

def create_coding_tool():
    agent = CodingAgent()
    return StructuredTool.from_function(
        func=agent.run,
        name="code_executor",
        description="Execute coding tasks: data processing, file manipulation, calculations"
    )
```

**3. Configure for Your Domain**

Modify `system_prompt.txt` to specialize for your use case:
- Data science: Add pandas/numpy emphasis
- DevOps: Add infrastructure focus
- Web scraping: Add requests/BeautifulSoup focus

**4. Add Custom Tools**

Extend `tools.py` with domain-specific tools:
```python
# In tools.py, add:
def database_query_func(query: str, connection_string: str) -> dict:
    """Execute database queries."""
    # Your implementation
    pass

database_query_tool = StructuredTool.from_function(...)
TOOLS.append(database_query_tool)
```

**5. Deploy as Microservice**

```dockerfile
# Dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "coding_service.py"]
```

**6. Monitor and Scale**

- Add Prometheus metrics
- Implement rate limiting
- Use Redis for task queue
- Deploy multiple instances with load balancer

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Areas for Contribution

1. **New Language Support** - Add executors for Go, Rust, Java, etc.
2. **Tool Development** - Create specialized tools (database access, API calls)
3. **Testing** - Expand test coverage, add integration tests
4. **Documentation** - Improve guides, add tutorials
5. **Performance** - Optimize execution, reduce latency
6. **Security** - Enhance sandboxing, add security audits

### Development Setup

```bash
git clone https://github.com/yourusername/coding-agent.git
cd coding-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install pytest pytest-cov  # For testing

# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=. tests/
```

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [LangChain](https://python.langchain.com/) framework
- Powered by [Google Gemini](https://ai.google.dev/) API
- Inspired by autonomous agent architectures (AutoGPT, BabyAGI)

---

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/yourusername/coding-agent/issues)
- **Discussions:** [GitHub Discussions](https://github.com/yourusername/coding-agent/discussions)
- **Documentation:** [Project Wiki](https://github.com/yourusername/coding-agent/wiki)

---

## ⭐ Star History

If you find this project useful, please consider giving it a star on GitHub!

---

**Made with ❤️ for the agentic AI community**
```bash
cp .env.example .env
# Edit .env and add your key
```

### "Module not found" errors

Install all dependencies:
```bash
pip install -r requirements.txt
```

### Execution timeouts

Increase timeout limits in `.env`:
```
DEFAULT_TIMEOUT=60
MAX_TIMEOUT=120
```

### Agent not responding

Try verbose mode to see detailed logs:
```bash
python agent.py --verbose
```

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Adding New Tools

1. Implement tool function in `tools.py`
2. Create Pydantic input schema
3. Wrap with `StructuredTool.from_function()`
4. Add to `TOOLS` list

### Contributing

Contributions welcome! Areas for improvement:

- [ ] Additional language support (Go, Rust, etc.)
- [ ] Package installation capability (pip, npm)
- [ ] Multi-file project generation
- [ ] Code review features
- [ ] Git integration
- [ ] Web UI

## License

This project is provided as-is for educational and development purposes.

## References

- [LangChain Documentation](https://python.langchain.com/)
- [Google Gemini API](https://ai.google.dev/docs)
- [Project Specification](PROJECT_SPEC.md)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs in `workspace/logs/`
3. Run with `--verbose` flag for detailed output
4. Consult [PROJECT_SPEC.md](PROJECT_SPEC.md) for implementation details
