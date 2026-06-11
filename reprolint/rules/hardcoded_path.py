"""R002 — hardcoded-path

Detects string literals that look like absolute or machine-specific file
system paths. Hardcoded paths only work on the machine they were written on,
making experiments impossible to reproduce elsewhere.

Examples flagged:
  - "/home/adia/datasets/imagenet"
  - "/Users/john/experiments/run1"
  - "~/data/train.csv"
  - "/tmp/results"
  - "C:\\Users\\adia\\model.pt"

Examples NOT flagged:
  - "https://example.com/data.zip"
  - "s3://my-bucket/data"
  - "./data/train.csv"          (relative — fine)
  - "data/train.csv"            (relative — fine)
"""

import ast
import re
from pathlib import Path
from typing import List

from reprolint.models import Issue, Severity
from reprolint.rules.base import Rule

# String prefixes that indicate machine-specific absolute paths.
# Order matters: more specific first.
_ABS_PREFIXES = (
    "/home/",
    "/Users/",
    "/root/",
    "/tmp/",
    "/var/",
    "/mnt/",
    "/opt/",
    "/media/",
    "~/",
)

# Windows absolute paths: letter followed by :\ or :/
_WINDOWS_ABS = re.compile(r"^[A-Za-z]:[/\\]")

# Schemes that look path-like but are NOT local paths — skip them.
_REMOTE_SCHEMES = re.compile(r"^(https?|s3|gs|ftp|ssh|hdfs|az)://")


def _is_hardcoded_path(value: str) -> bool:
    """Return True if the string looks like a hardcoded local absolute path."""
    if len(value) < 4:
        return False
    if _REMOTE_SCHEMES.match(value):
        return False
    if value.startswith(_ABS_PREFIXES):
        return True
    if _WINDOWS_ABS.match(value):
        return True
    return False


class HardcodedPathRule(Rule):
    id = "R002"
    name = "hardcoded-path"
    description = (
        "A hardcoded absolute path was found. "
        "This path only works on the machine it was written on."
    )

    def check(self, tree: ast.AST, file: Path) -> List[Issue]:
        issues = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.s, str):
                if _is_hardcoded_path(node.s):
                    issues.append(
                        Issue(
                            rule_id=self.id,
                            severity=Severity.ERROR,
                            message=f"Hardcoded path: '{node.s}'",
                            file=file,
                            line=node.lineno,
                            col=node.col_offset,
                            suggestion=(
                                "Use a relative path, an environment variable, "
                                "or a config file instead.\n"
                                "e.g.  DATA_DIR = os.environ.get('DATA_DIR', './data')"
                            ),
                        )
                    )
        return issues
