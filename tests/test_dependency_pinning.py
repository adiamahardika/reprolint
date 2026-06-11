"""Tests for R003 — loose-dependency-pinning."""

from pathlib import Path

from reprolint.rules.dependency_pinning import LoosePinningRule
from reprolint.models import Severity

FIXTURES = Path(__file__).parent / "fixtures"


def _check(fixture_name: str):
    path = FIXTURES / fixture_name
    return LoosePinningRule().check_text(path.read_text(), path)


class TestLoosePinning:
    def test_no_version_is_error(self):
        issues = _check("requirements_bad.txt")
        no_version = [i for i in issues if "numpy" in i.message]
        assert len(no_version) == 1
        assert no_version[0].severity == Severity.ERROR

    def test_range_spec_is_warning(self):
        issues = _check("requirements_bad.txt")
        range_issues = [i for i in issues if "torch" in i.message]
        assert len(range_issues) == 1
        assert range_issues[0].severity == Severity.WARNING

    def test_compatible_release_flagged(self):
        issues = _check("requirements_bad.txt")
        messages = [i.message for i in issues]
        assert any("scikit-learn" in m for m in messages)

    def test_all_flagged_are_R003(self):
        issues = _check("requirements_bad.txt")
        assert all(i.rule_id == "R003" for i in issues)

    def test_suggestion_present(self):
        issues = _check("requirements_bad.txt")
        assert all(i.suggestion for i in issues)

    def test_comments_not_flagged(self):
        issues = _check("requirements_bad.txt")
        # Lines starting with # should be skipped
        messages = [i.message for i in issues]
        assert not any("Fixture" in m for m in messages)


class TestExactlyPinned:
    def test_pinned_requirements_clean(self):
        issues = _check("requirements.txt")
        # comments and blanks should be skipped; all == pins should pass
        assert issues == []
