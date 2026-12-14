# ops-monorepo-affected

Git-diff dependency graph analyzer returning only impacted packages for lean CI matrices.
Written in Python for DevOps, observability, and release operations, it runs locally and its test suite is fully testable offline.

## Problem

Monorepo CI should test what changed plus everything that depends on it — no more, no less. This analyzer maps changed files to packages by longest path prefix, then walks the reverse dependency graph.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compute affected packages:

```bash
ops-monorepo-affected --graph graph.json --changed packages/core/src/index.ts
```

3. Emit a CI matrix:

```bash
ops-monorepo-affected --graph graph.json --changed-file changed.txt --matrix
```

## Architecture

The graph JSON maps each package to its directory prefix and dependency names. File ownership uses the longest matching prefix; dependents are found by BFS over the reversed graph. `--no-dependents` limits output to directly changed packages.

## Usage

```python
from ops_monorepo_affected import affected

report = affected(graph, ["packages/core/src/index.ts"])
print(report["affected"])
```

CLI flags: `--graph PATH` (required), `--changed PATH...`, `--changed-file PATH`, `--no-dependents`, `--matrix`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
