"""Small GitHub REST helpers for release-watch-lite."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

GITHUB_API = "https://api.github.com"


@dataclass(frozen=True)
class RepoRef:
    """A normalized GitHub repository reference."""

    owner: str
    name: str

    @property
    def slug(self) -> str:
        return f"{self.owner}/{self.name}"


@dataclass(frozen=True)
class RepoStatus:
    """Latest upstream release/tag status for a repository."""

    repo: RepoRef
    latest_release: str | None
    latest_release_url: str | None
    latest_tag: str | None
    latest_tag_url: str | None
    note: str


def parse_github_repo(value: str) -> RepoRef:
    """Parse a GitHub repository URL or owner/name slug.

    Supports values like:
    - https://github.com/siddsachar/Thoth
    - git@github.com:NousResearch/hermes-agent.git
    - siddsachar/Thoth
    """

    candidate = value.strip()
    if not candidate:
        raise ValueError("Repository value cannot be empty")

    if candidate.startswith("git@github.com:"):
        candidate = candidate.removeprefix("git@github.com:")
    elif "://" in candidate:
        parsed = urlparse(candidate)
        if parsed.netloc.lower() not in {"github.com", "www.github.com"}:
            raise ValueError(f"Not a GitHub URL: {value}")
        candidate = parsed.path.strip("/")

    if candidate.endswith(".git"):
        candidate = candidate[:-4]

    parts = [part for part in candidate.split("/") if part]
    if len(parts) < 2:
        raise ValueError(f"Expected GitHub repo as owner/name or URL: {value}")

    return RepoRef(owner=parts[0], name=parts[1])


def fetch_json(url: str, timeout: float = 10.0) -> Any:
    """Fetch JSON from a URL with a minimal User-Agent."""

    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "release-watch-lite/0.1",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:  # noqa: S310 - intentional GitHub API client
            payload = response.read().decode("utf-8")
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f"GitHub API error {exc.code} for {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Network error for {url}: {exc.reason}") from exc

    return json.loads(payload)


def get_repo_status(repo: RepoRef) -> RepoStatus:
    """Return latest release and tag information for a repository."""

    release = fetch_json(f"{GITHUB_API}/repos/{repo.slug}/releases/latest")
    tags = fetch_json(f"{GITHUB_API}/repos/{repo.slug}/tags") or []

    latest_release = None
    latest_release_url = None
    if isinstance(release, dict):
        latest_release = release.get("tag_name") or release.get("name")
        latest_release_url = release.get("html_url")

    latest_tag = None
    latest_tag_url = None
    if tags:
        first_tag = tags[0]
        latest_tag = first_tag.get("name")
        latest_tag_url = f"https://github.com/{repo.slug}/releases/tag/{latest_tag}" if latest_tag else None

    if latest_release and latest_tag:
        note = "release matches tag" if latest_release == latest_tag else "release differs from latest tag"
    elif latest_release:
        note = "release found; no tags found"
    elif latest_tag:
        note = "no release found; tag found"
    else:
        note = "no release or tag found"

    return RepoStatus(
        repo=repo,
        latest_release=latest_release,
        latest_release_url=latest_release_url,
        latest_tag=latest_tag,
        latest_tag_url=latest_tag_url,
        note=note,
    )
