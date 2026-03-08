"""Main agent orchestration for the Coding Sub-Agent.

Provides the CodingAgent class that wires up a LangChain AgentExecutor
with Google Gemini and five sandboxed tools (write_code, execute_code,
read_file, list_directory, save_output). Supports interactive CLI,
single-task, and programmatic usage.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

import config
from tools import TOOLS


class CodingAgent:
    """A coding agent that can write, execute, and debug code."""
    
    def __init__(self, verbose: bool = False):
        """Initialize the Coding Agent.
        
        Args:
            verbose: Whether to enable verbose output for debugging
        """
        self.verbose = verbose
        self._setup_workspace()
        self.llm = self._initialize_llm()
        self.system_prompt = self._load_system_prompt()
        self.tools = TOOLS
        self.agent_executor = self._create_agent()
        
    def _setup_workspace(self) -> None:
        """Create workspace directories if they don't exist."""
        workspace_path = Path(config.WORKSPACE_DIR)
        (workspace_path / "scripts").mkdir(parents=True, exist_ok=True)
        (workspace_path / "outputs").mkdir(parents=True, exist_ok=True)
        (workspace_path / "logs").mkdir(parents=True, exist_ok=True)
        
        if self.verbose:
            print(f"Workspace initialized at: {config.WORKSPACE_DIR}")
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize the Google Gemini LLM."""
        llm = ChatGoogleGenerativeAI(
            model=config.MODEL_NAME,
            google_api_key=config.GEMINI_API_KEY,
            temperature=config.TEMPERATURE,
            max_tokens=config.MAX_TOKENS,
        )
        
        if self.verbose:
            print(f"Initialized LLM: {config.MODEL_NAME}")
        
        return llm
    
    def _load_system_prompt(self) -> str:
        """Load system prompt from file."""
        prompt_file = Path(config.SYSTEM_PROMPT_FILE)
        
        if not prompt_file.exists():
            raise FileNotFoundError(f"System prompt file not found: {config.SYSTEM_PROMPT_FILE}")
        
        system_prompt = prompt_file.read_text(encoding='utf-8')
        
        # Replace /workspace/ with actual workspace directory path
        workspace_path = str(Path(config.WORKSPACE_DIR).resolve())
        system_prompt = system_prompt.replace('/workspace/', f'{workspace_path}/')
        
        if self.verbose:
            print(f"Loaded system prompt from: {config.SYSTEM_PROMPT_FILE}")
            print(f"Workspace path: {workspace_path}")
        
        return system_prompt
    
    def _create_agent(self) -> AgentExecutor:
        """Create the LangChain agent with tools."""
        # Create prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create tool calling agent
        agent = create_tool_calling_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create agent executor with verbosity for agent reasoning
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=self.verbose,
            max_iterations=15,
            handle_parsing_errors=True
        )
        
        if self.verbose:
            print("\n🤖 VERBOSE MODE: Showing agent reasoning and tool calls\n")
            print(f"Loaded {len(self.tools)} tools:")
            for tool in self.tools:
                print(f"  • {tool.name}: {tool.description[:60]}...")
            print()
        
        return agent_executor
    
    def run(self, task: str) -> str:
        """Execute a task through the agent.
        
        Args:
            task: The task description to execute
            
        Returns:
            The agent's response
        """
        try:
            if not self.verbose:
                print(f"\n🔄 Executing: {task}\n")
            
            result = self.agent_executor.invoke({"input": task})
            return result.get("output", "No output generated")
        except Exception as e:
            error_msg = f"Error executing task: {str(e)}"
            if self.verbose:
                import traceback
                error_msg += f"\n{traceback.format_exc()}"
            return error_msg
    
    def run_interactive(self) -> None:
        """Run the agent in interactive CLI mode."""
        print("=" * 70)
        print("Coding Agent v1.0")
        print(f"Workspace: {config.WORKSPACE_DIR}")
        print(f"Model: {config.MODEL_NAME}")
        print("=" * 70)
        print("\nCommands:")
        print("  'exit' or 'quit' - Exit the agent")
        print("  'clear' - Clear conversation history (not yet implemented)")
        print("  'help' - Show this help message")
        print("  'workspace' - Show workspace directory")
        print("\nType your task below and press Enter.\n")
        
        while True:
            try:
                # Get user input
                user_input = input("> ").strip()
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit']:
                    print("Goodbye!")
                    break
                
                if user_input.lower() == 'help':
                    print("\nCommands:")
                    print("  'exit' or 'quit' - Exit the agent")
                    print("  'clear' - Clear conversation history")
                    print("  'help' - Show this help message")
                    print("  'workspace' - Show workspace directory")
                    print("\nOtherwise, describe a task for the agent to solve.\n")
                    continue
                
                if user_input.lower() == 'workspace':
                    print(f"\nWorkspace: {config.WORKSPACE_DIR}")
                    print(f"  Scripts: {config.WORKSPACE_DIR}/scripts/")
                    print(f"  Outputs: {config.WORKSPACE_DIR}/outputs/")
                    print(f"  Logs: {config.WORKSPACE_DIR}/logs/\n")
                    continue
                
                if user_input.lower() == 'clear':
                    print("Note: Conversation history clearing not yet implemented.\n")
                    continue
                
                if not user_input:
                    continue
                
                # Execute task
                print()  # Blank line for readability
                response = self.run(user_input)
                print(f"\n{response}\n")
                
            except KeyboardInterrupt:
                print("\n\nInterrupted. Type 'exit' to quit.\n")
            except EOFError:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {str(e)}\n")


def main():
    """Main entry point for the Coding Agent."""
    parser = argparse.ArgumentParser(
        description="Coding Agent - A LangChain agent that solves tasks through programming"
    )
    parser.add_argument(
        "--task",
        type=str,
        help="Single task to execute (non-interactive mode)"
    )
    parser.add_argument(
        "--task-file",
        type=str,
        help="File containing task description"
    )
    parser.add_argument(
        "--workspace",
        type=str,
        help="Custom workspace directory (overrides env variable)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output for debugging"
    )
    
    args = parser.parse_args()
    
    # Override workspace if provided
    if args.workspace:
        config.WORKSPACE_DIR = args.workspace
        config.WORKSPACE_PATH = Path(args.workspace)
    
    try:
        # Initialize agent
        agent = CodingAgent(verbose=args.verbose)
        
        # Determine mode
        if args.task:
            # Single task mode
            print(f"Executing task: {args.task}\n")
            response = agent.run(args.task)
            print(f"\n{response}\n")
        
        elif args.task_file:
            # Task from file mode
            task_file = Path(args.task_file)
            if not task_file.exists():
                print(f"Error: Task file not found: {args.task_file}")
                sys.exit(1)
            
            task = task_file.read_text(encoding='utf-8').strip()
            print(f"Executing task from {args.task_file}:\n{task}\n")
            response = agent.run(task)
            print(f"\n{response}\n")
        
        else:
            # Interactive mode
            agent.run_interactive()
    
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
