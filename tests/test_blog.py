"""Regression tests for the generated blog and catalog."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import repo_check


class BlogTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        paths = patch.multiple(
            repo_check,
            ROOT=self.root,
            BLOG=self.root / "blog/README.md",
            CATALOG=self.root / "CATALOG.md",
            HEALTH=self.root / "CONTENT_HEALTH.md",
        )
        paths.start()
        self.addCleanup(paths.stop)
        self.entries = {}

    def add_post(self, path, title, **metadata):
        article = self.root / path
        article.parent.mkdir(parents=True, exist_ok=True)
        article.write_text(f"# {title}\n", encoding="utf-8")
        self.entries[path] = {
            "kind": "post",
            "freshness": "evergreen",
            "status": "active",
            "summary": "Check the answer.",
            **metadata,
        }
        return article

    def test_titles_relative_links_and_section_order(self):
        self.add_post("blog/guides/demo.md", "Run a test")
        self.add_post("blog/tips/a.md", "Write less")
        post = self.add_post("blog/tips/b.md", "Check first")
        post.write_text("```text\n# Sample\n```\n\n# Check first\n", encoding="utf-8")
        self.assertEqual(repo_check.check_registry(self.entries), [])

        blog = repo_check.build_blog(self.entries)
        self.assertIn("[Check first](tips/b.md)", blog)
        self.assertLess(blog.index("Check first"), blog.index("Write less"))
        self.assertLess(blog.index("## Tips"), blog.index("## Guides"))
        self.assertNotIn("#comparisons", blog)
        self.assertNotIn("Sample", blog)
        catalog = repo_check.build_catalog(self.entries)
        self.assertIn("[Run a test](blog/guides/demo.md)", catalog)

    def test_generated_index_is_excluded_and_summary_changes_require_refresh(self):
        path = "blog/tips/a.md"
        self.add_post(path, "Check first")
        for file, text in repo_check.generated_files(self.entries).items():
            file.write_text(text, encoding="utf-8")
        self.assertEqual(repo_check.check_registry(self.entries), [])
        self.assertEqual(repo_check.check_generated(self.entries), [])
        self.entries[path]["summary"] = "Read the source."
        errors = repo_check.check_generated(self.entries)
        self.assertEqual(len(errors), 1)
        self.assertIn("blog/README.md is out of date", errors[0])

    def test_misplaced_and_incomplete_posts_are_reported(self):
        self.add_post("blog/other/demo.md", "Wrong section")
        self.add_post("blog/tips/b.md", "First\n\n# Second", summary="  ")
        self.add_post("blog/tips/c.md", "Bad kind", kind="guide")
        self.add_post("blog/tips/d.md", "Bad summary", summary="one\ntwo")
        self.add_post("skills/a.md", "Wrong root")
        errors = "\n".join(repo_check.check_registry(self.entries))
        self.assertIn("use blog/<section>", errors)
        self.assertIn("single level-1 title", errors)
        self.assertEqual(errors.count("one-line summary"), 2)
        self.assertIn("must have kind 'post'", errors)
        self.assertIn("posts belong under blog/", errors)

    def test_unregistered_post_fails_coverage(self):
        self.add_post("blog/tips/missing.md", "Missing")
        errors = repo_check.check_registry({})
        self.assertIn("blog/tips/missing.md: content file is missing", errors[0])


if __name__ == "__main__":
    unittest.main()
