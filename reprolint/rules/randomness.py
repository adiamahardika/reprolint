"""R001 — missing-random-seed

Detects when a library capable of random number generation is imported
but no seed is set, making results non-reproducible across runs.

Covers: numpy, torch, random (stdlib), tensorflow
"""

import ast
from pathlib import Path
from typing import Dict, List, Set

from reprolint.models import Issue, Severity
from reprolint.rules.base import Rule

# Maps library root name -> set of known seed-setting dotted call patterns.
# Keys match what you'd get from `import numpy as np` (root = "numpy")
# or `import torch` (root = "torch").
SEED_PATTERNS: Dict[str, Set[str]] = {
    "numpy": {"numpy.random.seed", "np.random.seed"},
    "torch": {
        "torch.manual_seed",
        "torch.cuda.manual_seed",
        "torch.cuda.manual_seed_all",
    },
    "random": {"random.seed"},
    "tensorflow": {"tensorflow.random.set_seed", "tf.random.set_seed"},
}

SUGGESTIONS: Dict[str, str] = {
    "numpy": "np.random.seed(42)  # use a config-driven seed, not a magic number",
    "torch": (
        "torch.manual_seed(42)\n"
        "torch.cuda.manual_seed_all(42)\n"
        "# consider also: torch.backends.cudnn.deterministic = True"
    ),
    "random": "random.seed(42)  # use a config-driven seed, not a magic number",
    "tensorflow": "tf.random.set_seed(42)",
}


class RandomSeedRule(Rule):
    id = "R001"
    name = "missing-random-seed"
    description = (
        "A random-capable library is imported but no seed is set. "
        "Results will differ between runs."
    )

    def check(self, tree: ast.AST, file: Path) -> List[Issue]:
        imported = self._find_random_imports(tree)
        if not imported:
            return []

        seeded = self._find_seed_calls(tree)

        issues = []
        for lib, import_line in imported.items():
            if lib not in seeded:
                issues.append(
                    Issue(
                        rule_id=self.id,
                        severity=Severity.WARNING,
                        message=(
                            f"'{lib}' imported but no seed set — "
                            "results will differ between runs"
                        ),
                        file=file,
                        line=import_line,
                        suggestion=SUGGESTIONS.get(lib, f"Set a seed for {lib}"),
                    )
                )

        return issues

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _find_random_imports(self, tree: ast.AST) -> Dict[str, int]:
        """Return {lib_root: line_number} for every seeded library imported."""
        found: Dict[str, int] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in SEED_PATTERNS and root not in found:
                        found[root] = node.lineno
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    root = node.module.split(".")[0]
                    if root in SEED_PATTERNS and root not in found:
                        found[root] = node.lineno
        return found

    def _find_seed_calls(self, tree: ast.AST) -> Set[str]:
        """Return set of lib roots for which a seed call was found anywhere in the tree."""
        seeded: Set[str] = set()
        all_patterns = {
            pattern: lib
            for lib, patterns in SEED_PATTERNS.items()
            for pattern in patterns
        }

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                call_str = _dotted_name(node.func)
                if call_str and call_str in all_patterns:
                    seeded.add(all_patterns[call_str])

        return seeded


def _dotted_name(node: ast.expr) -> str:
    """Reconstruct a dotted attribute chain from an AST node.

    e.g.  np.random.seed  ->  "np.random.seed"
          torch.manual_seed  ->  "torch.manual_seed"
    Returns "" if the node isn't a simple Name or Attribute chain.
    """
    parts: List[str] = []
    current = node
    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value
    if isinstance(current, ast.Name):
        parts.append(current.id)
        return ".".join(reversed(parts))
    return ""
