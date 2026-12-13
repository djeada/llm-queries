"""Offline regression checks for external link classification.

A local HTTP server stands in for real sites so the test needs no network.
"""

from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_external_links", ROOT / "scripts" / "check_external_links.py"
)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

# path -> (HEAD status, GET status)
ROUTES = {
    "/ok": (200, 200),
    "/head-404-get-ok": (404, 200),  # the Kaggle behaviour that broke CI
    "/head-405-get-ok": (405, 200),
    "/head-403-get-ok": (403, 200),
    "/gone-404": (404, 404),
    "/gone-410": (410, 410),
    "/auth": (403, 403),
    "/rate-limited": (429, 429),
    "/server-error": (500, 500),
}


class Handler(BaseHTTPRequestHandler):
    def respond(self, index: int) -> None:
        status = ROUTES.get(self.path, (404, 404))[index]
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self) -> None:
        self.respond(0)

    def do_GET(self) -> None:
        self.respond(1)

    def log_message(self, *args) -> None:
        pass


class RequestUrlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def check(self, path: str):
        return checker.request_url(self.base + path, timeout=5)

    def test_reachable_link_is_ok(self):
        self.assertEqual(self.check("/ok")[:2], ("ok", 200))

    def test_head_failure_does_not_condemn_a_link_that_get_serves(self):
        for path in ("/head-404-get-ok", "/head-405-get-ok", "/head-403-get-ok"):
            with self.subTest(path=path):
                self.assertEqual(self.check(path)[:2], ("ok", 200))

    def test_missing_on_get_is_broken(self):
        self.assertEqual(self.check("/gone-404")[:2], ("broken", 404))
        self.assertEqual(self.check("/gone-410")[:2], ("broken", 410))

    def test_blocks_and_server_errors_are_only_warnings(self):
        self.assertEqual(self.check("/auth")[:2], ("warning", 403))
        self.assertEqual(self.check("/rate-limited")[:2], ("warning", 429))
        self.assertEqual(self.check("/server-error")[:2], ("warning", 500))

    def test_unreachable_host_is_a_warning(self):
        host = HTTPServer(("127.0.0.1", 0), Handler)
        port = host.server_port
        host.server_close()  # nothing listens on this port any more
        status, code, _ = checker.request_url(f"http://127.0.0.1:{port}/", timeout=2)
        self.assertEqual((status, code), ("warning", None))


class ChangedFilesTests(unittest.TestCase):
    """--changed-from limits link discovery to Markdown touched by a branch."""

    def git(self, *args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=self.root, check=True, capture_output=True,
        )

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="link-changed-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q", "-b", "main")
        (self.root / "old.md").write_text("[a](https://example.com/old)\n")
        (self.root / "notes.txt").write_text("not markdown\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "base")
        self.git("switch", "-q", "-c", "topic")
        (self.root / "new.md").write_text("[b](https://example.com/new)\n")
        (self.root / "notes.txt").write_text("still not markdown\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "topic")

    def test_only_changed_markdown_is_listed(self):
        self.assertEqual(checker.changed_markdown("main", self.root), {"new.md"})

    def test_discovery_is_limited_to_changed_files(self):
        only = checker.changed_markdown("main", self.root)
        self.assertEqual(
            checker.discover_links(self.root, only), {"https://example.com/new": ["new.md"]}
        )

    def test_without_a_filter_every_file_is_scanned(self):
        self.assertEqual(
            set(checker.discover_links(self.root)),
            {"https://example.com/old", "https://example.com/new"},
        )

    def test_modified_file_is_included_deleted_file_is_not(self):
        (self.root / "old.md").write_text("[a](https://example.com/old2)\n")
        (self.root / "new.md").unlink()
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "edit and delete")
        self.assertEqual(checker.changed_markdown("main", self.root), {"old.md"})


if __name__ == "__main__":
    unittest.main()
