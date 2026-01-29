# SWE-Agent Trajectory Analysis

An analysis of **SWE-Agent** trajectories examining how AI coding agents approach software bug fixing. This project provides both automated analysis scripts and detailed qualitative assessments of agent behavior patterns.

## Overview

[SWE-Agent](https://github.com/princeton-nlp/SWE-agent) is an autonomous AI system that solves GitHub issues by navigating codebases, writing code, and running tests. This repository analyzes 8 SWE-Agent trajectories to understand:

- **Reproduction strategies**: How agents create and use reproduction tests
- **Codebase navigation**: Search patterns and exploration techniques
- **Tool usage**: Frequency and patterns of shell commands and agent tools
- **Success/failure factors**: What distinguishes successful from unsuccessful attempts

## Project Structure

```
├── code.py                    # Analysis scripts for trajectory processing
├── *.json                     # Detailed analysis for each trajectory
└── TRAJECTORY_FORMAT.md       # Documentation of trajectory file structure
```

> **Note**: The raw trajectory files (~10MB each) are not included in this repository.
> See [TRAJECTORY_FORMAT.md](TRAJECTORY_FORMAT.md) for the file format and links to download trajectories from SWE-bench.

## Analysis Scripts

The `code.py` module provides three analysis functions:

### `locate_reproduction_code(instance_id)`

Identifies steps where the agent creates reproduction tests by detecting:

- File creation with reproduction-related keywords (`reproduce`, `test_`, `debug`, etc.)
- Thought patterns indicating reproduction intent

### `locate_search(instance_id)`

Finds codebase navigation steps including:

- SWE-Agent commands: `find_file`, `search_file`, `search_dir`, `view`
- Shell commands: `find`, `grep`, `cat`, `ls`, `tree`, `head`, `tail`

### `locate_tool_use(instance_id)`

Extracts tool usage statistics:

- Counts all agent tools and shell commands
- Handles compound commands (`&&`, `||`, `|`, `;`)
- Detects embedded tools in `-exec` and `xargs` patterns

## Usage

```bash
python code.py
```

**Output:**

- `locate_reproduction_code.log` - Steps where reproduction tests are created
- `locate_search.log` - Steps where search/navigation occurs
- `locate_tool_use.log` - Tool usage frequency counts
- Updates `Tool-use analysis` field in each trajectory's JSON file

## Analysis JSON Format

Each trajectory has a corresponding `.json` file with the following structure:

| Field                                   | Description                                       |
| --------------------------------------- | ------------------------------------------------- |
| `Traj ID`                               | Trajectory identifier                             |
| `Issue Summary`                         | Brief description of the bug being fixed          |
| `Interaction Summary`                   | Overview of the agent's approach and outcome      |
| `Reproduction Code`                     | How the agent created and used reproduction tests |
| `1.1`                                   | Did the agent create reproduction code? (YES/NO)  |
| `1.2`                                   | Detailed explanation of reproduction strategy     |
| `Search for the issue`                  | How the agent located relevant code               |
| `2.1`                                   | Did the agent use search commands? (YES/NO)       |
| `2.2`                                   | Detailed explanation of search strategy           |
| `Edit the Code`                         | Description of the patch applied                  |
| `Test changes on the reproduction code` | How the fix was verified                          |
| `4.1`                                   | Did the reproduction test pass? (YES/NO)          |
| `4.2`                                   | Detailed explanation of test results              |
| `Tool-use analysis`                     | Dictionary mapping tool names to usage counts     |

## Analyzed Trajectories

| Repository | Issue ID                                               | Agent           |
| ---------- | ------------------------------------------------------ | --------------- |
| django     | django-12308, django-15973, django-16938, django-12193 | Claude 4 Sonnet |
| matplotlib | matplotlib-22865, matplotlib-24627                     | Claude 4 Sonnet |
| sympy      | sympy-18763                                            | Claude 4 Sonnet |
| pytest     | pytest-6197                                            | Claude 4 Sonnet |

## Key Findings

### Common Agent Behaviors

- **Reproduction first**: Most successful trajectories begin with creating a reproduction script
- **Iterative testing**: Agents frequently run reproduction scripts after each code change
- **Search patterns**: `grep` and `find` are the most commonly used search tools
- **Compound commands**: Agents chain commands with `&&` for efficient navigation

### Success Factors

- Clear reproduction tests that isolate the bug
- Systematic codebase exploration before editing
- Running tests after each modification

### Failure Patterns

- Running out of budget before submission
- Excessive exploration without targeted action
- Missing edge cases in fixes

## Related Resources

- [SWE-Agent](https://github.com/princeton-nlp/SWE-agent) by Princeton NLP
- [SWE-bench](https://www.swebench.com/) - The benchmark these trajectories come from

## Requirements

- Python 3.8+
- No external dependencies (uses only standard library)

## License

This analysis is provided for educational and research purposes.
