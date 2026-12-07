# Blast Radius Mapper

A Python CLI for answering “who calls this function?” before a refactor. It builds a call graph from local source, follows callers back through their dependents and can overlay line coverage from your test run.

![Interactive call graph centred on a selected function](docs/screenshot_focused.png)

## Try it on the included fixture

Use Python 3.10 or later. From the repository root, install the package in a virtual environment and analyse `core.validate`.

```bash
python -m pip install -e ".[dev]"
blast-radius list tests/fixtures/simple_project
blast-radius analyze tests/fixtures/simple_project --function core.validate
```

The fixture includes two direct callers, `core.process_data` and `test_core.test_validate_empty`. Start there, then follow the transitive dependents. Compare your output with the [stored report](tests/fixtures/simple_project/result.json).

## Use it in a review

| Question | Command or option |
| --- | --- |
| Which names can I analyse? | `blast-radius list PATH` |
| Which functions depend on this one? | `blast-radius analyze PATH --function MODULE.FUNCTION` |
| Can I keep the result for a review? | Add `--json report.json` to the analysis command. |
| What does the whole graph look like? | `blast-radius graph PATH --output graph.html` |
| Which affected lines did tests execute? | Run `coverage run -m pytest` in the target project, export `coverage json -o coverage.json`, then add `--coverage coverage.json`. |

Import resolution and Python’s C3 method resolution order help connect calls to definitions. Runtime monkey-patching and dynamically constructed calls can escape static resolution. The confidence score is a heuristic for deciding where to inspect or add tests.

## Development

```bash
python -m pytest
ruff check src/
mypy src/
```

[CLI implementation](src/blast_radius_mapper/cli.py) · [Benchmarks](benchmarks/benchmark_suite.py) · [MIT license](LICENSE)
