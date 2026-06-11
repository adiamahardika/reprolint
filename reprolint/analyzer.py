"""Core analyzer — parses Python files and runs all registered rules."""

import ast
from pathlib import Path
from typing import List

from reprolint.models import Issue
from reprolint.rules.base import Rule, TextRule
from reprolint.rules.randomness import RandomSeedRule
from reprolint.rules.hardcoded_path import HardcodedPathRule
from reprolint.rules.dependency_pinning import LoosePinningRule


class Analyzer:
    def __init__(self) -> None:
        # AST rules — applied to every .py file
        self.rules: List[Rule] = [
            RandomSeedRule(),
            HardcodedPathRule(),
        ]

        # Text rules — applied to matching config/requirements files
        self.text_rules: List[TextRule] = [
            LoosePinningRule(),
        ]

        # Build a lookup: filename -> list of text rules that apply
        self._text_rule_map: dict[str, List[TextRule]] = {}
        for rule in self.text_rules:
            for fname in rule.filenames:
                self._text_rule_map.setdefault(fname, []).append(rule)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(self, file: Path) -> List[Issue]:
        """Parse a single Python file and return all issues found."""
        try:
            source = file.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(file))
        except SyntaxError:
            return []
        except Exception:
            return []

        issues: List[Issue] = []
        for rule in self.rules:
            issues.extend(rule.check(tree, file))

        return sorted(issues, key=lambda i: i.line)

    def analyze_text_file(self, file: Path) -> List[Issue]:
        """Run applicable text rules against a non-Python file."""
        rules = self._text_rule_map.get(file.name, [])
        if not rules:
            return []

        try:
            content = file.read_text(encoding="utf-8")
        except Exception:
            return []

        issues: List[Issue] = []
        for rule in rules:
            issues.extend(rule.check_text(content, file))

        return sorted(issues, key=lambda i: i.line)

    def analyze_path(self, path: Path) -> List[Issue]:
        """Analyze a file or directory recursively.

        - .py files → AST rules
        - requirements*.txt, pyproject.toml, setup.cfg → text rules
        """
        if path.is_file():
            return self._analyze_single(path)

        all_issues: List[Issue] = []
        # Python source files
        for py_file in sorted(path.rglob("*.py")):
            all_issues.extend(self.analyze(py_file))
        # Config / requirements files
        for fname in self._text_rule_map:
            for match in sorted(path.rglob(fname)):
                all_issues.extend(self.analyze_text_file(match))

        return all_issues

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _analyze_single(self, file: Path) -> List[Issue]:
        if file.suffix == ".py":
            return self.analyze(file)
        return self.analyze_text_file(file)
