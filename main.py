#!/usr/bin/env python3
"""Agentic AI - Single agent with tool use and reasoning loop."""
import json
import subprocess
from openai import OpenAI

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "Math expression to evaluate"}},
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "shell_command",
            "description": "Execute a safe shell command (ls, date, whoami, pwd, echo)",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "Shell command to run"}},
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read contents of a file",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "File path to read"}},
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"},
                    "content": {"type": "string", "description": "Content to write"}
                },
                "required": ["path", "content"]
            }
        }
    }
]

SAFE_COMMANDS = {"ls", "date", "whoami", "pwd", "echo", "cat", "head", "tail", "wc"}

def calculator(expression: str) -> str:
    try:
        allowed = set("0123456789+-*/.() ")
        if not all(c in allowed for c in expression):
            return "Error: Invalid characters in expression"
        return str(eval(expression))
    except Exception as e:
        return f"Error: {e}"

def shell_command(command: str) -> str:
    cmd_name = command.split()[0] if command.split() else ""
    if cmd_name not in SAFE_COMMANDS:
        return f"Error: Command '{cmd_name}' not allowed. Safe commands: {SAFE_COMMANDS}"
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=10)
        return result.stdout or result.stderr or "Command executed"
    except Exception as e:
        return f"Error: {e}"

def read_file(path: str) -> str:
    try:
        with open(path) as f:
            return f.read()[:2000]
    except Exception as e:
        return f"Error: {e}"

def write_file(path: str, content: str) -> str:
    try:
        with open(path, "w") as f:
            f.write(content)
        return f"Written to {path}"
    except Exception as e:
        return f"Error: {e}"

TOOL_FUNCTIONS = {
    "calculator": calculator,
    "shell_command": shell_command,
    "read_file": read_file,
    "write_file": write_file
}

class Agent:
    def __init__(self, model: str = "gpt-4o-mini", max_iterations: int = 10):
        self.client = OpenAI()
        self.model = model
        self.max_iterations = max_iterations
        self.messages = []

    def reset(self):
        self.messages = [{"role": "system", "content":
            "You are a helpful agent with access to tools. Use them to complete tasks. "
            "Think step by step. When done, provide a final answer."}]

    def execute_tool(self, name: str, args: dict) -> str:
        if name in TOOL_FUNCTIONS:
            return TOOL_FUNCTIONS[name](**args)
        return f"Unknown tool: {name}"

    def run(self, task: str) -> str:
        self.reset()
        self.messages.append({"role": "user", "content": task})
        print(f"\n{'='*60}\nTask: {task}\n{'='*60}")

        for i in range(self.max_iterations):
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                tools=TOOLS,
                tool_choice="auto"
            )
            msg = response.choices[0].message
            self.messages.append(msg)

            if msg.tool_calls:
                for tool_call in msg.tool_calls:
                    name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)
                    print(f"\n[Tool] {name}({args})")
                    result = self.execute_tool(name, args)
                    print(f"[Result] {result[:200]}...")
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })
            else:
                print(f"\n[Agent] {msg.content}")
                return msg.content

        return "Max iterations reached"

def main():
    agent = Agent()

    tasks = [
        "What is 25 * 17 + 123?",
        "What's the current date and who is the current user?",
        "Create a file called hello.txt with 'Hello from Agent!'",
    ]

    for task in tasks:
        agent.run(task)
        print()

if __name__ == "__main__":
    main()
