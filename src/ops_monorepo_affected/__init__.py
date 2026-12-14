"""Monorepo affected-package detection."""

from .core import affected, build_reverse_index, ci_matrix, dependents_closure, package_for_file

__version__ = "0.1.0"
__all__ = ["affected", "build_reverse_index", "ci_matrix", "dependents_closure", "package_for_file"]
