"""Tests for R001 — missing-random-seed."""

import ast
from pathlib import Path

import pytest

from reprolint.rules.randomness import RandomSeedRule

FIXTURES = Path(__file__).parent / "fixtures"


def _check(fixture_name: str):
    path = FIXTURES / fixture_name
    source = path.read_text()
    tree = ast.parse(source)
    return RandomSeedRule().check(tree, path)


class TestMissingSeed:
    def test_both_libs_flagged(self):
        issues = _check("missing_seed.py")
        libs = {i.message.split("'")[1] for i in issues}
        assert libs == {"numpy", "torch"}

    def test_correct_rule_id(self):
        issues = _check("missing_seed.py")
        assert all(i.rule_id == "R001" for i in issues)

    def test_issue_count(self):
        issues = _check("missing_seed.py")
        assert len(issues) == 2


class TestSeedPresent:
    def test_no_issues_when_seeded(self):
        issues = _check("has_seed.py")
        assert issues == []


class TestPartialSeed:
    def test_only_unseeded_lib_flagged(self):
        issues = _check("partial_seed.py")
        assert len(issues) == 1
        assert "torch" in issues[0].message

    def test_seeded_lib_not_flagged(self):
        issues = _check("partial_seed.py")
        flagged_libs = {i.message.split("'")[1] for i in issues}
        assert "numpy" not in flagged_libs


class TestStdlibRandom:
    def test_stdlib_random_flagged(self):
        issues = _check("stdlib_random.py")
        assert len(issues) == 1
        assert "random" in issues[0].message


class TestSuggestions:
    def test_suggestion_present(self):
        issues = _check("missing_seed.py")
        assert all(i.suggestion for i in issues)

    def test_numpy_suggestion_content(self):
        issues = _check("missing_seed.py")
        numpy_issues = [i for i in issues if "numpy" in i.message]
        assert any("seed" in i.suggestion for i in numpy_issues)
