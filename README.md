# reprolint

**A linter for reproducibility issues in scientific Python code.**

Research code is full of bugs that don't crash your program — they silently make your results impossible to reproduce. Generic linters (ruff, flake8) don't catch them. `reprolint` does.

```
$ reprolint check ./experiments

W train.py:4   [R001]  'torch' imported but no seed set — results will differ between runs
  → torch.manual_seed(42)
  → torch.cuda.manual_seed_all(42)

E train.py:11  [R002]  Hardcoded path: '/home/adia/datasets/imagenet'
  → Use a relative path or environment variable instead.
  → e.g.  DATA_DIR = os.environ.get('DATA_DIR', './data')

W requirements.txt:2  [R003]  'numpy' uses a range specifier '>=1.24' — a newer version
                               may be installed on a different machine
  → Pin it exactly, e.g.:  numpy==1.26.2

2 errors, 2 warnings found.
```

---

## Why this exists

Reproducibility is a foundational problem in machine learning research. Studies show that a significant fraction of published ML results cannot be reproduced, often due to undocumented implementation details — unseeded randomness, environment differences, or machine-specific paths that never make it into the paper.

`reprolint` is a static analysis tool that catches these issues before they ship, the same way a linter catches style errors before they get reviewed.

---

## Install

```bash
pip install reprolint
```

Requires Python 3.9+.

---

## Usage

```bash
# Check a single file
reprolint check train.py

# Check an entire project
reprolint check ./my_project

# JSON output (for CI integration)
reprolint check ./my_project --format json

# Suppress suggestions
reprolint check ./my_project --no-suggestions
```

Exit code is `1` if any issues are found, `0` otherwise — works naturally in CI.

---

## Rules

| ID   | Name                     | Severity | Applies to          | Description                                                         |
|------|--------------------------|----------|---------------------|---------------------------------------------------------------------|
| R001 | missing-random-seed      | warning  | `.py`               | `numpy`, `torch`, `random`, or `tensorflow` imported without a seed |
| R002 | hardcoded-path           | error    | `.py`               | Absolute or machine-specific file paths (`/home/`, `~/`, `C:\`)    |
| R003 | loose-dependency-pinning | error/warning | `requirements*.txt` | Package has no version pin or uses a range (`>=`, `~=`)        |

---

## Pre-commit hook

Add to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/yourusername/reprolint
    rev: v0.1.0
    hooks:
      - id: reprolint
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New rule ideas and bug reports are welcome — especially if you find a reproducibility anti-pattern in the wild that reprolint misses.

---

## Roadmap

- [ ] R004 — unseeded dataset loading (detect unversioned `load_dataset`, `pd.read_csv(url)`)
- [ ] R005 — non-deterministic ops (`torch.use_deterministic_algorithms` not set)
- [ ] R006 — results written without run ID (overwriting output files across runs)
- [ ] Notebook (`.ipynb`) support
- [ ] `pyproject.toml` dependency checking
- [ ] VS Code extension

---

## License

MIT
