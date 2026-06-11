"""Tests for R002 — hardcoded-path."""

import ast
from pathlib import Path

from reprolint.rules.hardcoded_path import HardcodedPathRule

FIXTURES = Path(__file__).parent / "fixtures"


def _check(fixture_name: str):
    path = FIXTURES / fixture_name
    tree = ast.parse(path.read_text())
    return HardcodedPathRule().check(tree, path)


class TestHardcodedPaths:
    def test_absolute_linux_path_flagged(self):
        issues = _check("hardcoded_paths.py")
        messages = [i.message for i in issues]
        assert any("/home/adia" in m for m in messages)

    def test_macos_path_flagged(self):
        issues = _check("hardcoded_paths.py")
        messages = [i.message for i in issues]
        assert any("/Users/john" in m for m in messages)

    def test_tilde_path_flagged(self):
        issues = _check("hardcoded_paths.py")
        messages = [i.message for i in issues]
        assert any("~/results" in m for m in messages)

    def test_tmp_path_flagged(self):
        issues = _check("hardcoded_paths.py")
        messages = [i.message for i in issues]
        assert any("/tmp/scratch" in m for m in messages)

    def test_windows_path_flagged(self):
        issues = _check("hardcoded_paths.py")
        messages = [i.message for i in issues]
        assert any("C:\\" in m for m in messages)

    def test_all_flagged_are_R002(self):
        issues = _check("hardcoded_paths.py")
        assert all(i.rule_id == "R002" for i in issues)

    def test_suggestion_present(self):
        issues = _check("hardcoded_paths.py")
        assert all(i.suggestion for i in issues)


class TestNoHardcodedPaths:
    def test_relative_paths_not_flagged(self):
        issues = _check("no_hardcoded_paths.py")
        assert issues == []

    def test_s3_url_not_flagged(self):
        issues = _check("no_hardcoded_paths.py")
        assert issues == []

    def test_https_url_not_flagged(self):
        issues = _check("no_hardcoded_paths.py")
        assert issues == []
