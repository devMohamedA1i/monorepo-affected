"""Monorepo affected-package detection from a dependency graph and changed files."""

from __future__ import annotations

from collections import deque


def build_reverse_index(packages):
    """packages: mapping name -> {"path": str, "deps": [package names]}."""
    dependents = {name: set() for name in packages}
    for name, spec in (packages or {}).items():
        for dep in (spec or {}).get("deps") or []:
            dependents.setdefault(dep, set()).add(name)
    return dependents


def package_for_file(packages, file_path):
    target = str(file_path).replace("\\", "/")
    best = None
    best_len = -1
    for name, spec in (packages or {}).items():
        prefix = str((spec or {}).get("path", "")).replace("\\", "/").rstrip("/")
        matched = prefix and (target == prefix or target.startswith(prefix + "/"))
        if matched and len(prefix) > best_len:
            best = name
            best_len = len(prefix)
    return best


def direct_affected(packages, changed_files):
    return sorted({name for name in (package_for_file(packages, f) for f in changed_files) if name})


def dependents_closure(packages, seeds):
    dependents = build_reverse_index(packages)
    seen = set(seeds or [])
    queue = deque(seeds or [])
    while queue:
        current = queue.popleft()
        for dependent in dependents.get(current, set()):
            if dependent not in seen:
                seen.add(dependent)
                queue.append(dependent)
    return seen


def affected(packages, changed_files, include_dependents=True):
    direct = direct_affected(packages, changed_files)
    result = dependents_closure(packages, direct) if include_dependents else set(direct)
    return {
        "direct": direct,
        "affected": sorted(result),
        "dependents_only": sorted(result - set(direct)),
    }


def ci_matrix(packages, changed_files, include_dependents=True):
    report = affected(packages, changed_files, include_dependents)
    return [
        {
            "package": name,
            "path": (packages.get(name) or {}).get("path", ""),
            "direct": name in report["direct"],
        }
        for name in report["affected"]
    ]
