import json
import os
import re
from pathlib import Path
from typing import Dict, List

ASSIGNED_TRAJECTORIES = [
    "20250522_sweagent_claude-4-sonnet-20250514@django__django-12308",
    "20250522_sweagent_claude-4-sonnet-20250514@django__django-15973",
    "20250522_sweagent_claude-4-sonnet-20250514@django__django-16938",
    "20250522_sweagent_claude-4-sonnet-20250514@django__django-12193",
    "20250522_sweagent_claude-4-sonnet-20250514@matplotlib__matplotlib-22865",
    "20250522_sweagent_claude-4-sonnet-20250514@matplotlib__matplotlib-24627",
    "20250522_sweagent_claude-4-sonnet-20250514@sympy__sympy-18763",
    "20250522_sweagent_claude-4-sonnet-20250514@pytest-dev__pytest-6197",
]


def load_trajectory(instance_id: str) -> Dict:
    """Load a trajectory file for a given instance ID."""
    # Determine which agent folder based on the instance_id prefix
    if instance_id.startswith("20250522_sweagent_claude"):
        agent_folder = "sweagent_claud4"
    elif instance_id.startswith("20250511_sweagent_lm"):
        agent_folder = "sweagent_lm"
    else:
        raise ValueError(f"Unknown agent type for instance: {instance_id}")
    
    # Extract the problem name from instance_id (after the @ symbol)
    problem_name = instance_id.split("@")[1]
    
    # Construct the path to the trajectory file
    traj_path = Path("CS598_TRAJ") /agent_folder / "trajs" / problem_name / f"{problem_name}.traj"
    
    if not traj_path.exists():
        raise FileNotFoundError(f"Trajectory file not found: {traj_path}")
    
    with open(traj_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def locate_reproduction_code(instance_id: str) -> List[int]:
    """
    Find trajectory steps where the agent creates a reproduction test.
    
    Args:
        instance_id: ID of the instance
    
    Returns:
        List of step numbers where reproduction code is created
    """
    try:
        data = load_trajectory(instance_id)
        reproduction_steps = []
        
        for i, step in enumerate(data['trajectory'], start=1):
            action = step.get('action', '')
            thought = step.get('thought', '').lower()
            
            # Check if action is creating a file
            if action.startswith('str_replace_editor create'):
                # Extract filename from the action
                # Format: str_replace_editor create <filename> ...
                parts = action.split()
                if len(parts) >= 3:
                    filename = parts[2].lower()
                    
                    # Check for reproduction-related keywords in filename
                    reproduction_keywords = ['reproduce', 'repro', 'debug', 'test_', 'test.', 'check_', 'verif', 'validat']
                    if any(keyword in filename for keyword in reproduction_keywords):
                        reproduction_steps.append(i)
                        continue
            
            # Also check thought for reproduction intent
            thought_keywords = ['reproduc', 'repro', 'test the', 'test case', 'verify the', 
                               'confirm the', 'demonstrate the', 'check if', 'replicate']
            if any(keyword in thought for keyword in thought_keywords):
                # Only add if it's a create action
                if 'create' in action:
                    if i not in reproduction_steps:
                        reproduction_steps.append(i)
        
        return reproduction_steps
    except Exception as e:
        print(f"Error processing {instance_id}: {e}")
        return []


def locate_search(instance_id: str) -> List[int]:
    """
    Find trajectory steps where the model searches or navigates inside the codebase.
    
    Args:
        instance_id: ID of the instance
    
    Returns:
        List of step numbers where search/navigation occurs
    """
    try:
        data = load_trajectory(instance_id)
        search_steps = []
        
        # Define search/navigation commands
        # SWE-Agent specific commands
        swe_search_commands = ['find_file', 'search_file', 'search_dir', 'str_replace_editor view']
        # Bash commands for searching/navigation
        bash_search_commands = ['find ', 'grep ', 'cat ', 'ls ', 'tree ', 'head ', 'tail ', 'less ', 'more ']
        # Combine all search commands
        search_commands = swe_search_commands + bash_search_commands
        
        for i, step in enumerate(data['trajectory'], start=1):
            action = step.get('action', '')
            
            # Check if action contains any search/navigation command
            for cmd in search_commands:
                if action.startswith(cmd) or f' {cmd}' in action or action.startswith(f'{cmd.strip()}'):
                    search_steps.append(i)
                    break
        
        return search_steps
    except Exception as e:
        print(f"Error processing {instance_id}: {e}")
        return []


def locate_tool_use(instance_id: str) -> Dict[str, int]:
    """
    Extract tool usage statistics from trajectories.
    
    Args:
        instance_id: ID of the instance
    
    Returns:
        Dictionary with tool names as keys and usage counts as values
    """
    # SWE-Agent specific tools (str_replace_editor subcommands + submit)
    AGENT_TOOLS = {
        'view', 'create', 'str_replace', 'insert', 'undo_edit', 'submit'
    }
    
    # Shell commands (built-ins and POSIX utilities, NOT external programs)
    SHELL_COMMANDS = {
        # Navigation & file operations
        'cd', 'ls', 'pwd', 'mkdir', 'rmdir', 'rm', 'cp', 'mv', 'touch', 'chmod', 'chown',
        # File viewing
        'cat', 'head', 'tail', 'less', 'more',
        # Search tools
        'grep', 'find', 'locate', 'which', 'whereis',
        # Text processing
        'sed', 'awk', 'sort', 'uniq', 'wc', 'cut', 'tr', 'xargs',
        # Shell built-ins
        'echo', 'export', 'source', 'env', 'printenv',
        # Archive/compression
        'tar', 'unzip', 'zip', 'gzip',
        # Misc utilities
        'diff', 'patch', 'tree',
        # Package libraries
        'pip', 'python', 'python3', 'pytest', 'mypy', 'coverage', 'django-admin', 'pytest-xdist',
        'ipython', 'poetry', 'pipenv', 'virtualenv', 'tox', 'black', 'isort', 'flake8', 'pylint', 'bandit',
        'pre-commit', 'nose', 'pytest-cov', 'pytest-mock', 'twine', 'wheel', 'setuptools', 'build'
    }
    
    # Combined whitelist
    VALID_TOOLS = AGENT_TOOLS | SHELL_COMMANDS
    
    try:
        data = load_trajectory(instance_id)
        tool_usage = {}
        
        def extract_tool_name(cmd: str) -> str:
            """Extract the tool name from a single command."""
            cmd = cmd.strip()
            if not cmd:
                return ""
            
            # Handle str_replace_editor commands - use just the subcommand as the key
            if cmd.startswith('str_replace_editor'):
                parts = cmd.split()
                if len(parts) >= 2:
                    # Return just the subcommand (view, create, str_replace, insert, undo_edit)
                    return parts[1]
                else:
                    return "str_replace_editor"
            else:
                # Extract first word as tool name
                return cmd.split()[0] if cmd.split() else cmd
        
        def extract_embedded_tools(cmd: str) -> List[str]:
            """Extract tools embedded in -exec or xargs patterns."""
            embedded = []
            
            # Pattern for find -exec <tool> ... \;
            # Matches: -exec grep, -exec python, etc.
            exec_match = re.search(r'-exec\s+(\S+)', cmd)
            if exec_match:
                tool = exec_match.group(1)
                if tool in VALID_TOOLS:
                    embedded.append(tool)
            
            # Pattern for xargs <tool>
            # Matches: xargs grep, xargs rm, etc.
            xargs_match = re.search(r'xargs\s+(\S+)', cmd)
            if xargs_match:
                tool = xargs_match.group(1)
                if tool in VALID_TOOLS:
                    embedded.append(tool)
            
            return embedded
        
        def count_tool(cmd: str):
            """Count the main tool and any embedded tools from a command."""
            # Count the main tool
            tool = extract_tool_name(cmd)
            if tool and tool in VALID_TOOLS:
                tool_usage[tool] = tool_usage.get(tool, 0) + 1
            
            # Count embedded tools (e.g., grep inside find -exec)
            for embedded_tool in extract_embedded_tools(cmd):
                tool_usage[embedded_tool] = tool_usage.get(embedded_tool, 0) + 1
        
        for i, step in enumerate(data['trajectory']):
            action = step.get('action', '').strip()
            
            if not action:
                continue
            
            # Handle compound commands (e.g., "cd /testbed && grep test.py")
            # Split by &&, ||, |, ; and count EACH command
            if ' && ' in action or ' || ' in action or ' | ' in action or '; ' in action:
                commands = re.split(r'\s*(?:&&|\|\||;|\|)\s*', action)
                for cmd in commands:
                    cmd = cmd.strip()
                    if not cmd:
                        continue
                    count_tool(cmd)
            else:
                count_tool(action)
        
        return tool_usage
    except Exception as e:
        print(f"Error processing {instance_id}: {e}")
        return {}


def main():
    """Main function to generate all log files."""
    
    # Generate locate_reproduction_code.log
    print("Generating locate_reproduction_code.log...")
    with open("locate_reproduction_code.log", "w", encoding="utf-8") as f:
        for instance_id in ASSIGNED_TRAJECTORIES:
            try:
                steps = locate_reproduction_code(instance_id)
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Reproduction code steps: {steps}\n")
                f.write(f"Total: {len(steps)} steps\n")
                f.write("-" * 80 + "\n")
            except Exception as e:
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Error: {str(e)}\n")
                f.write("-" * 80 + "\n")
    
    # Generate locate_search.log
    print("Generating locate_search.log...")
    with open("locate_search.log", "w", encoding="utf-8") as f:
        for instance_id in ASSIGNED_TRAJECTORIES:
            try:
                steps = locate_search(instance_id)
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Search/navigation steps: {steps}\n")
                f.write(f"Total: {len(steps)} steps\n")
                f.write("-" * 80 + "\n")
            except Exception as e:
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Error: {str(e)}\n")
                f.write("-" * 80 + "\n")
    
    # Generate locate_tool_use.log and update JSON files
    print("Generating locate_tool_use.log and updating JSON files...")
    with open("locate_tool_use.log", "w", encoding="utf-8") as f:
        for instance_id in ASSIGNED_TRAJECTORIES:
            try:
                tool_usage = locate_tool_use(instance_id)
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Tool usage:\n")
                for tool, count in sorted(tool_usage.items(), key=lambda x: x[1], reverse=True):
                    f.write(f"  {tool}: {count}\n")
                f.write("-" * 80 + "\n")
                
                # Update the corresponding JSON file with tool usage
                problem_name = instance_id.split("@")[1]
                json_path = Path(f"{problem_name}.json")
                
                # Load existing JSON or create new dict
                if json_path.exists():
                    with open(json_path, 'r', encoding='utf-8') as jf:
                        json_data = json.load(jf)
                else:
                    json_data = {}
                
                # Set the Tool-use analysis field
                json_data["Tool-use analysis"] = tool_usage
                
                # Write back to JSON file
                with open(json_path, 'w', encoding='utf-8') as jf:
                    json.dump(json_data, jf, indent=4)
                
                print(f"  Updated {json_path}")
                
            except Exception as e:
                f.write(f"Instance: {instance_id}\n")
                f.write(f"Error: {str(e)}\n")
                f.write("-" * 80 + "\n")
    
    print("All log files generated successfully!")


if __name__ == "__main__":
    main()
