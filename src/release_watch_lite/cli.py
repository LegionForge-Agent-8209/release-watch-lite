"""Command-line interface for release-watch-lite."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterable

from .github import RepoStatus, get_repo_status, parse_github_repo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release-watch-lite",
        description="Check GitHub repositories for latest release and latest tag.",
    )
    parser.add_argument("repos", nargs="+", help="GitHub repository URLs or owner/name slugs")
    parser.add_argument(
        "--show-urls",
        action="store_true",
        help="Include release/tag URLs after the summary table.",
    )
    return parser


def format_table(statuses: Iterable[RepoStatus]) -> str:
    rows = [
        (
            status.repo.slug,
            status.latest_release or "-",
            status.latest_tag or "-",
            status.note,
        )
        for status in statuses
    ]
    headers = ("Repository", "Latest release", "Latest tag", "Status")
    widths = [len(header) for header in headers]
    for row in rows:
        widths = [max(width, len(cell)) for width, cell in zip(widths, row)]

    def render(row: tuple[str, str, str, str]) -> str:
        return "  ".join(cell.ljust(width) for cell, width in zip(row, widths))

    lines = [render(headers), render(tuple("-" * width for width in widths))]
    lines.extend(render(row) for row in rows)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    statuses: list[RepoStatus] = []
    had_error = False
    for value in args.repos:
        try:
            repo = parse_github_repo(value)
            statuses.append(get_repo_status(repo))
        except Exception as exc:  # CLI boundary: report error and continue with non-zero exit.
            had_error = True
            print(f"error: {value}: {exc}", file=sys.stderr)

    if statuses:
        print(format_table(statuses))

        if args.show_urls:
            print()
            for status in statuses:
                print(f"{status.repo.slug}:")
                print(f"  release: {status.latest_release_url or '-'}")
                print(f"  tag:     {status.latest_tag_url or '-'}")

    return 1 if had_error else 0


if __name__ == "__main__":
    raise SystemExit(main())
