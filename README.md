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

## Limitations

- **Static AST scope:** Dynamic dispatch, monkey-patching, `getattr`, callbacks passed by reference, and runtime registration are missed.
- **`--max-nodes` ignored on `graph`:** [src/blast_radius_mapper/cli.py](src/blast_radius_mapper/cli.py) defines `--max-nodes` for `blast-radius graph`, but `_cmd_graph()` does not forward it to `AnalysisConfig` or `render_full_graph()`.
- **Unresolved calls dropped:** `call_graph.py` counts unresolved edges while building the graph, then omits them from the NetworkX graph, so `trace_blast_radius()` always records `unresolved_calls: []` in JSON output.
- **Uncalibrated confidence heuristic:** The score weights target coverage (`0.30`), average dependent coverage (`0.25`), fan-out (`0.15`), depth (`0.10`), and test reachability (`0.20`). It is a ranking heuristic, not a calibrated defect probability.
- **Entry points flagged by `--dead-code`:** Zero-in-degree detection skips tests and select dunders, so CLI commands, route handlers, and exported library functions appear as candidates.
- **Minor label inconsistency:** `scorer.py` still contains an unused `score_label()` helper returning emoji labels, whereas `ImpactResult.risk_label` in `models.py` emits ASCII (`[RISKY]`).

[CLI](src/blast_radius_mapper/cli.py) · [Pipeline](src/blast_radius_mapper/pipeline.py) · [Benchmarks](benchmarks/benchmark_suite.py) · [MIT license](LICENSE)
