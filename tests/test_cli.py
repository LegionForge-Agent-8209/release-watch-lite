import contextlib
import io
import unittest
from unittest.mock import patch

from release_watch_lite.cli import format_table, main
from release_watch_lite.github import RepoRef, RepoStatus


class FormatTableTests(unittest.TestCase):
    def test_format_table_contains_status(self):
        output = format_table([
            RepoStatus(
                repo=RepoRef("org", "repo"),
                latest_release="v1.0.0",
                latest_release_url="https://example.test/release",
                latest_tag="v1.0.0",
                latest_tag_url="https://example.test/tag",
                note="release matches tag",
            )
        ])
        self.assertIn("org/repo", output)
        self.assertIn("v1.0.0", output)
        self.assertIn("release matches tag", output)


class MainTests(unittest.TestCase):
    @patch("release_watch_lite.cli.get_repo_status")
    def test_main_success(self, get_repo_status):
        get_repo_status.return_value = RepoStatus(
            repo=RepoRef("org", "repo"),
            latest_release="v1.0.0",
            latest_release_url=None,
            latest_tag="v1.0.0",
            latest_tag_url=None,
            note="release matches tag",
        )
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(main(["org/repo"]), 0)
        self.assertIn("org/repo", stdout.getvalue())

    @patch("release_watch_lite.cli.get_repo_status")
    def test_main_reports_invalid_repo_but_continues(self, get_repo_status):
        get_repo_status.return_value = RepoStatus(
            repo=RepoRef("org", "repo"),
            latest_release="v1.0.0",
            latest_release_url=None,
            latest_tag="v1.0.0",
            latest_tag_url=None,
            note="release matches tag",
        )
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            self.assertEqual(main(["not-a-slug", "org/repo"]), 1)
        self.assertIn("org/repo", stdout.getvalue())
        self.assertIn("error: not-a-slug:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
