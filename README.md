# Blast Radius Mapper

Local CLI for mapping Python function callers, transitive dependents, and optional test coverage before changing a function. Everything runs offline against local source files and writes an interactive HTML graph or JSON report.

![Blast radius graph centered on a selected function](docs/screenshot_focused.png)

## Problem this solves

When editing a shared Python helper, grep finds names rather than resolved callers across imports and inheritance. This tool builds an AST-based call graph and traces reverse reachability so you can see which callers and tests are connected to a change before refactoring.

## Install and run

Python 3.10+ required:

```bash
python -m pip install -e ".[dev]"
blast-radius list tests/fixtures/simple_project
blast-radius analyze tests/fixtures/simple_project --function core.validate
```

On the included fixture, `core.validate` reports confidence `28% - [RISKY]`, 2 direct callers (`core.process_data`, `test_core.test_validate_empty`), 6 transitive dependents, and 3 covering tests. The saved output is in [tests/fixtures/simple_project/result.json](tests/fixtures/simple_project/result.json).

Common options:

- Save machine-readable output: `blast-radius analyze PATH --function MODULE.FUNCTION --json report.json`
- Render the whole project graph: `blast-radius graph PATH --output full_graph.html`
- Overlay `coverage.py` line coverage: generate `coverage json -o coverage.json` after `coverage run -m pytest`, then pass `--coverage coverage.json`
- Flag zero-in-degree functions: add `--dead-code` to `analyze`

## How it works

1. Scans local `.py` files and parses them with Python's stdlib `ast` module.
2. Builds a symbol table of functions and classes, resolves imports, and computes C3 MRO for class hierarchies.
3. Walks function bodies to build a NetworkX `DiGraph` of resolved caller -> callee edges.
4. Runs reverse BFS from the target function to collect direct callers, transitive dependents, depth map, and reachable test functions.
5. Computes a weighted five-factor confidence score (`scorer.py`) and writes a pyvis HTML graph and optional JSON report.

Stack: Python 3.10+, `ast`, NetworkX, pyvis, `coverage.py`, pytest, ruff, mypy.

## Checks

```bash
python -m pytest
ruff check src/
ruff format --check
mypy src/
```

## Interpreting the output

- The graph is static. Dynamic dispatch, callbacks, `getattr` and runtime registration can hide real edges. The JSON includes unresolved calls from the target separately so they cannot inflate the graph.
- `--dead-code` lists candidates. Framework entry points and public library functions can be in use even with no internal caller.
- The confidence score combines coverage, fan-out, depth and reachable tests. Use it to prioritize review. A score of 28% does not mean a 72% chance of a defect.
- On larger projects run `blast-radius graph PATH --max-nodes 200` to display the highest-degree nodes. [Regression tests](tests/test_graph_options.py) cover the node budget and unresolved calls.

[CLI](src/blast_radius_mapper/cli.py) · [Pipeline](src/blast_radius_mapper/pipeline.py) · [Benchmarks](benchmarks/benchmark_suite.py) · [MIT license](LICENSE)
