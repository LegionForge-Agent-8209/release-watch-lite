import unittest
from unittest.mock import patch

from release_watch_lite.github import RepoRef, get_repo_status, parse_github_repo


class ParseGitHubRepoTests(unittest.TestCase):
    def test_parse_https_url(self):
        repo = parse_github_repo("https://github.com/siddsachar/Thoth")
        self.assertEqual(repo, RepoRef("siddsachar", "Thoth"))

    def test_parse_slug(self):
        repo = parse_github_repo("NousResearch/hermes-agent")
        self.assertEqual(repo, RepoRef("NousResearch", "hermes-agent"))

    def test_parse_ssh_url(self):
        repo = parse_github_repo("git@github.com:LegionForge-Agent-8209/release-watch-lite.git")
        self.assertEqual(repo, RepoRef("LegionForge-Agent-8209", "release-watch-lite"))

    def test_reject_non_github_url(self):
        with self.assertRaises(ValueError):
            parse_github_repo("https://example.com/org/repo")


class RepoStatusTests(unittest.TestCase):
    @patch("release_watch_lite.github.fetch_json")
    def test_status_release_matches_tag(self, fetch_json):
        fetch_json.side_effect = [
            {"tag_name": "v1.0.0", "html_url": "https://github.com/org/repo/releases/tag/v1.0.0"},
            [{"name": "v1.0.0"}],
        ]
        status = get_repo_status(RepoRef("org", "repo"))
        self.assertEqual(status.latest_release, "v1.0.0")
        self.assertEqual(status.latest_tag, "v1.0.0")
        self.assertEqual(status.note, "release matches tag")

    @patch("release_watch_lite.github.fetch_json")
    def test_status_no_release_with_tag(self, fetch_json):
        fetch_json.side_effect = [None, [{"name": "v0.1.0"}]]
        status = get_repo_status(RepoRef("org", "repo"))
        self.assertIsNone(status.latest_release)
        self.assertEqual(status.latest_tag, "v0.1.0")
        self.assertEqual(status.note, "no release found; tag found")


if __name__ == "__main__":
    unittest.main()
