# Trajectory File Format

This document describes the structure of SWE-Agent trajectory files (`.traj`) used in this analysis.

## Overview

Trajectory files are JSON documents that record every step an AI agent takes while attempting to solve a GitHub issue. Each trajectory captures the agent's thoughts, actions, observations, and state changes throughout the problem-solving process.

## File Structure

```json
{
  "trajectory": [
    {
      "action": "str_replace_editor view /testbed",
      "observation": "Here's the files and directories...",
      "response": "I'll help you implement the necessary changes...",
      "thought": "Let's start by exploring the repository structure...",
      "execution_time": 0.258,
      "state": {
        "working_dir": "/testbed",
        "diff": ""
      },
      "query": [...],
      "extra_info": {}
    },
    // ... more steps
  ]
}
```

## Step Fields

| Field               | Type   | Description                                                                           |
| ------------------- | ------ | ------------------------------------------------------------------------------------- |
| `action`            | string | The command executed (e.g., `str_replace_editor view`, `grep -n`, `python script.py`) |
| `observation`       | string | Output/result of the action                                                           |
| `thought`           | string | Agent's reasoning before taking the action                                            |
| `response`          | string | Agent's natural language response                                                     |
| `execution_time`    | float  | Time in seconds to execute the action                                                 |
| `state.working_dir` | string | Current working directory                                                             |
| `state.diff`        | string | Cumulative diff of file changes                                                       |
| `query`             | array  | Message history for this step                                                         |
| `extra_info`        | object | Additional metadata                                                                   |

## Common Actions

### SWE-Agent Tools

- `str_replace_editor view <path>` - View file contents
- `str_replace_editor create <path>` - Create a new file
- `str_replace_editor str_replace <path>` - Replace text in a file
- `submit` - Submit the solution

### Shell Commands

- `cd`, `ls`, `pwd` - Navigation
- `grep`, `find` - Search
- `python <script>` - Run Python code
- `cat`, `head`, `tail` - View files

## Example: First Steps of a Trajectory

Here's what the beginning of `django__django-12308.traj` looks like:

**Step 1: Initial exploration**

```json
{
  "action": "str_replace_editor view /testbed",
  "thought": "I'll help you implement the necessary changes to fix the JSONField display issue in Django admin when fields are readonly. Let's start by exploring the repository structure...",
  "observation": "Here's the files and directories up to 2 levels deep in /testbed..."
}
```

**Step 2: Locate relevant code**

```json
{
  "action": "str_replace_editor view /testbed/django/contrib/admin/utils.py",
  "thought": "Now let's look at the specific file mentioned in the PR description...",
  "observation": "Here's the result of running `cat -n` on /testbed/django/contrib/admin/utils.py..."
}
```

**Step 3: Search for specific function**

```json
{
  "action": "grep -n \"def display_for_field\" /testbed/django/contrib/admin/utils.py",
  "thought": "Let me search for the display_for_field function specifically...",
  "observation": "380:def display_for_field(value, field, empty_value_display):"
}
```

## Trajectory Source

The trajectories analyzed in this project come from the [SWE-bench Verified](https://www.swebench.com/) benchmark, generated using SWE-agent 1.0 with Claude 4 Sonnet.

## Related Resources

- **SWE-Agent**: [github.com/princeton-nlp/SWE-agent](https://github.com/princeton-nlp/SWE-agent)
- **SWE-bench**: [swe-bench.github.io](https://www.swebench.com/)
- **SWE-bench Leaderboard**: [swebench.com/leaderboard](https://www.swebench.com/)
- **Paper**: [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793)

## Viewing Trajectories

To explore trajectories interactively, you can use the SWE-Agent inspector tool:

```bash
# Install SWE-Agent
pip install sweagent

# Run the inspector on a trajectory file
python -m sweagent.inspector <trajectory_file>.traj
```
