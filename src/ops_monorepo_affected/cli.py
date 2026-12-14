"""CLI for ops-monorepo-affected."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import affected, ci_matrix


def build_parser():
    p = argparse.ArgumentParser(
        prog="ops-monorepo-affected",
        description="Compute impacted monorepo packages from changed files.",
    )
    p.add_argument("--graph", type=Path, required=True, help="JSON: {name: {path, deps}}")
    p.add_argument("--changed", nargs="+", default=[], help="changed file paths")
    p.add_argument("--changed-file", type=Path, help="file with one changed path per line")
    p.add_argument("--no-dependents", action="store_true", help="only directly changed packages")
    p.add_argument("--matrix", action="store_true", help="emit a CI matrix instead of the report")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        packages = json.loads(args.graph.read_text(encoding="utf-8"))
        changed = list(args.changed)
        if args.changed_file:
            changed += [
                line.strip() for line in args.changed_file.read_text().splitlines() if line.strip()
            ]
        if args.matrix:
            print(json.dumps(ci_matrix(packages, changed, not args.no_dependents), indent=2))
        else:
            report = affected(packages, changed, not args.no_dependents)
            print(
                json.dumps(report, indent=2)
                if args.json
                else "\n".join(report["affected"]) or "no affected packages"
            )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
