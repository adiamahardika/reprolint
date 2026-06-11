# Contributing to reprolint

Thanks for your interest. Contributions are welcome — especially new rules, false positive fixes, and test cases from real research repos.

## Getting started

```bash
git clone https://github.com/yourusername/reprolint
cd reprolint
pip install -e ".[dev]"
pytest tests/
```

## Adding a new rule

Every rule lives in `reprolint/rules/`. There are two base classes:

- `Rule` — for Python AST-based checks (`.py` files)
- `TextRule` — for plain-text checks (`requirements.txt`, config files)

### AST rule (Python files)

Create `reprolint/rules/your_rule.py`:

```python
import ast
from pathlib import Path
from typing import List
from reprolint.models import Issue, Severity
from reprolint.rules.base import Rule

class YourRule(Rule):
    id = "R00X"
    name = "your-rule-name"
    description = "One-line description of what this catches."

    def check(self, tree: ast.AST, file: Path) -> List[Issue]:
        issues = []
        for node in ast.walk(tree):
            # inspect nodes, append Issue(...) when found
            pass
        return issues
```

Then register it in `reprolint/analyzer.py`:

```python
from reprolint.rules.your_rule import YourRule

class Analyzer:
    def __init__(self):
        self.rules = [
            RandomSeedRule(),
            HardcodedPathRule(),
            YourRule(),   # add here
        ]
```

### Text rule (requirements files, config files)

Same pattern but extend `TextRule` and implement `check_text(content, file)` instead. Set `filenames` to the tuple of filenames it applies to.

## Tests

Every rule needs:

1. A fixture in `tests/fixtures/` that triggers the rule
2. A fixture that should pass cleanly
3. Tests in `tests/test_your_rule.py` covering both cases

Run the full suite before submitting:

```bash
pytest tests/ -v
```

## Rule design guidelines

- **Prefer false negatives over false positives.** It's better to miss a genuine issue than to flag something that's actually fine. Researchers will disable a rule they don't trust.
- **Explain *why* in the message**, not just what. `"No seed set"` is less useful than `"'torch' imported but no seed set — results will differ between runs"`.
- **Every issue needs a suggestion.** Tell the user what to do, not just what's wrong.
- **Severity:** use `ERROR` for issues that will definitely cause irreproducibility, `WARNING` for issues that are likely but may have legitimate exceptions.

## Pull requests

- Keep PRs focused — one rule or fix per PR
- Include tests
- Update the rule table in `README.md`
