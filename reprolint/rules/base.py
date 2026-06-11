import ast
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from reprolint.models import Issue


class Rule(ABC):
    """Base class for AST-based rules (applied to .py files).

    Subclasses must define:
        id:          unique rule identifier, e.g. "R001"
        name:        kebab-case name, e.g. "missing-random-seed"
        description: one-line explanation of what the rule checks
    """

    id: str
    name: str
    description: str

    @abstractmethod
    def check(self, tree: ast.AST, file: Path) -> List[Issue]:
        """Run the rule against a parsed AST and return any issues found."""
        ...


class TextRule(ABC):
    """Base class for text-based rules (applied to non-Python files).

    Used for requirements.txt, pyproject.toml, setup.cfg, etc.

    Subclasses must define:
        id:          unique rule identifier, e.g. "R003"
        name:        kebab-case name
        description: one-line explanation
        filenames:   tuple of filenames this rule applies to (exact match)
    """

    id: str
    name: str
    description: str
    filenames: tuple  # e.g. ("requirements.txt", "requirements-dev.txt")

    @abstractmethod
    def check_text(self, content: str, file: Path) -> List[Issue]:
        """Run the rule against raw file content and return any issues found."""
        ...
