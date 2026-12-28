"""Offline tests of PDF link extraction and HTTP classification."""
import socket
import ssl
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pymupdf as pdf

from check_links import check, collect, public_socket

DOI = "https://doi.org/10.1234/example"
SITE = "https://example.org/paper"


class LinkTests(unittest.TestCase):
    def test_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / name for name in ("cv.pdf", "cv-brief.pdf")]
            for path in paths:
                with pdf.open() as doc:
                    for _ in range(2):
                        page = doc.new_page()
                        page.insert_link({"kind": pdf.LINK_URI, "from": pdf.Rect(1, 1, 30, 30),
                                          "uri": DOI})
                    doc.save(path)
            self.assertEqual(collect(paths), {DOI: {path.name: {1, 2} for path in paths}})

    def test_syntax(self):
        for bad in ("doi.org/10.1234/paper", "https://doi.org/10.1/foo",
                    "https://doi.org/10.1234/", "file:///a.pdf", "mailto:bad"):
            self.assertEqual(check(bad, offline=True)[0], "broken")
        self.assertEqual(check(DOI, offline=True)[0], "syntax only")
        self.assertEqual(check("mailto:me@example.org")[0], "syntax only")

    @patch("check_links.fetch")
    def test_doi(self, fetch):
        fetch.return_value = (404, None)
        self.assertIn("DOI not found", check(DOI)[1])
        for code, state in [(200, "ok"), (403, "review"), (404, "broken"), (429, "review")]:
            fetch.side_effect = [(302, SITE), (code, None)]
            result, reason = check(DOI)
            self.assertEqual(result, state)
            self.assertIn("DOI resolved", reason)

    @patch("check_links.fetch")
    def test_redirects(self, fetch):
        fetch.side_effect = [(301, "/new"), (200, None)]
        self.assertEqual(check(SITE)[0], "ok")
        self.assertEqual(fetch.call_args.args[0].path, "/new")
        fetch.side_effect = [(302, SITE)]
        self.assertEqual(check(SITE)[0], "review")

    @patch("check_links.time.sleep")
    @patch("check_links.request")
    def test_retries(self, request, sleep):
        request.side_effect = [(404, None), (200, None)]
        self.assertEqual(check(SITE)[0], "ok")
        request.side_effect = [(410, None), (410, None)]
        self.assertEqual(check(SITE)[0], "broken")
        request.side_effect = socket.timeout()
        self.assertEqual(check(SITE)[0], "review")

    @patch("check_links.fetch", side_effect=ssl.SSLCertVerificationError("hostname mismatch"))
    def test_certificate_failure(self, fetch):
        self.assertEqual(check(SITE), ("review", "SSLCertVerificationError"))

    def test_private_destinations(self):
        for address in ("127.0.0.1", "::1", "169.254.169.254", "10.0.0.1"):
            with self.assertRaisesRegex(OSError, "no public"):
                public_socket((address, 443), 1)


if __name__ == "__main__":
    unittest.main()
