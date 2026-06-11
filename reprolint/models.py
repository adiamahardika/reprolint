from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass
class Issue:
    rule_id: str
    severity: Severity
    message: str
    file: Path
    line: int
    col: int = 0
    suggestion: str = ""

    def to_dict(self) -> dict:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "message": self.message,
            "file": str(self.file),
            "line": self.line,
            "col": self.col,
            "suggestion": self.suggestion,
        }

    def __str__(self) -> str:
        location = f"{self.file}:{self.line}"
        severity_label = self.severity.value.upper()
        return f"{location}: [{self.rule_id}] {severity_label}: {self.message}"
