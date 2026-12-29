# Efficient debugging in Python

Demo code for a talk on debugging Python efficiently, from `print()` to attaching VS Code to a service in Docker.

Topics:
- `print()` and why it does not scale
- `logging` with levels and a log file
- VS Code breakpoints: conditional expressions, hit counts, logpoints and "wait for breakpoint"
- Attaching the VS Code debugger to a FastAPI service in Docker with `debugpy`

## Requirements
- [uv](https://docs.astral.sh/uv/)
- [Task](https://taskfile.dev/)
- Docker
- VS Code with the Python Debugger extension (`ms-python.debugpy`)

## Files
| File | Purpose |
|------|---------|
| `constants.py` | PoP latency data and region budgets |
| `pops.py` | PoP health report |
| `pops_logging.py` | Same report, with logging to `pops.log` |
| `main.py` | FastAPI service around the report |
| `.vscode/launch.json` | Debug configs: **Run pops.py** and **Attach to container** |

## Usage
```sh
uv sync                                # create .venv
task pops                              # run the report
LOG_LEVEL=DEBUG task pops:log          # run with debug logging, see pops.log
task up                                # start the API container (debugpy on localhost:5678)
task curl:par                          # call the API
task down                              # stop the container
```

In VS Code, run **Attach to container** (F5) to debug the running service.

Run `task` to list all tasks.
