"""R003 — loose-dependency-pinning

Detects packages in requirements files that are not exactly pinned, making
the environment non-reproducible (a later `pip install` may pull a different
version and change results).

Severity:
  ERROR   — no version specified at all (e.g. `torch`)
  WARNING — version range specified (e.g. `torch>=2.0`, `torch~=2.0`)

Only `==` pinning (e.g. `torch==2.1.0`) is considered reproducible.

Applies to files whose names match `filenames` (see below).
"""

import re
from pathlib import Path
from typing import List

from reprolint.models import Issue, Severity
from reprolint.rules.base import TextRule

# Matches a PEP 508 dependency line, capturing name and version specifier.
# Ignores comments, blank lines, and options like -r, --index-url.
_DEP_LINE = re.compile(
    r"^\s*"
    r"(?P<name>[A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?)"  # package name
    r"\s*(?P<spec>[^;#\n]*?)"                                  # version spec (optional)
    r"\s*(?:[;#].*)?$"                                         # extras / comment
)

# Version operators that indicate a pinned (exact) version
_EXACT_PIN = re.compile(r"==\s*\d")

# Version operators that are "ranged" (not exact)
_RANGE_SPEC = re.compile(r"[><!~]=?|~=")

# Lines to skip entirely
_SKIP_LINE = re.compile(r"^\s*($|#|-r\s|-c\s|--)")


class LoosePinningRule(TextRule):
    id = "R003"
    name = "loose-dependency-pinning"
    description = (
        "Package has no exact version pin. "
        "Future installs may use a different version and change results."
    )
    filenames = (
        "requirements.txt",
        "requirements-dev.txt",
        "requirements-test.txt",
        "requirements-base.txt",
    )

    def check_text(self, content: str, file: Path) -> List[Issue]:
        issues = []
        for lineno, raw_line in enumerate(content.splitlines(), start=1):
            if _SKIP_LINE.match(raw_line):
                continue

            m = _DEP_LINE.match(raw_line)
            if not m:
                continue

            name = m.group("name")
            spec = m.group("spec").strip()

            if not spec:
                # No version at all
                issues.append(Issue(
                    rule_id=self.id,
                    severity=Severity.ERROR,
                    message=f"'{name}' has no version pin — any version will be installed",
                    file=file,
                    line=lineno,
                    suggestion=f"Pin it exactly, e.g.:  {name}==<version>",
                ))
            elif not _EXACT_PIN.search(spec):
                # Has a specifier but not an exact pin
                issues.append(Issue(
                    rule_id=self.id,
                    severity=Severity.WARNING,
                    message=(
                        f"'{name}' uses a range specifier '{spec.strip()}' — "
                        "a newer version may be installed on a different machine"
                    ),
                    file=file,
                    line=lineno,
                    suggestion=f"Pin it exactly, e.g.:  {name}==<version>",
                ))

        return issues
