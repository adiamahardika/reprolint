"""reprolint CLI entry point."""

import json
import sys
from pathlib import Path

import click

from reprolint import __version__
from reprolint.analyzer import Analyzer
from reprolint.models import Severity


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--format",
    "output_format",
    default="text",
    type=click.Choice(["text", "json"]),
    show_default=True,
    help="Output format.",
)
@click.option(
    "--no-suggestions",
    is_flag=True,
    default=False,
    help="Suppress fix suggestions in text output.",
)
@click.version_option(__version__, "-V", "--version")
def main(path: Path, output_format: str, no_suggestions: bool) -> None:
    """Check Python files for reproducibility issues.

    PATH can be a single .py file or a directory (searched recursively).

    Exits with code 1 if any issues are found, 0 otherwise.
    """
    analyzer = Analyzer()
    issues = analyzer.analyze_path(path)

    if output_format == "json":
        click.echo(json.dumps([i.to_dict() for i in issues], indent=2))
    else:
        _print_text(issues, show_suggestions=not no_suggestions)

    if issues:
        errors = sum(1 for i in issues if i.severity == Severity.ERROR)
        warnings = sum(1 for i in issues if i.severity == Severity.WARNING)
        summary_parts = []
        if errors:
            summary_parts.append(click.style(f"{errors} error(s)", fg="red", bold=True))
        if warnings:
            summary_parts.append(click.style(f"{warnings} warning(s)", fg="yellow", bold=True))
        click.echo(f"\n{', '.join(summary_parts)} found.")
        sys.exit(1)
    else:
        click.echo(click.style("No issues found.", fg="green"))
        sys.exit(0)


def _print_text(issues, show_suggestions: bool) -> None:
    for issue in issues:
        icon = click.style("E", fg="red", bold=True) if issue.severity.value == "error" \
            else click.style("W", fg="yellow", bold=True)
        location = click.style(f"{issue.file}:{issue.line}", bold=True)
        rule = click.style(f"[{issue.rule_id}]", fg="cyan")
        click.echo(f"{icon} {location}  {rule}  {issue.message}")
        if show_suggestions and issue.suggestion:
            for line in issue.suggestion.splitlines():
                click.echo(f"  {click.style('→', fg='blue')} {line}")
