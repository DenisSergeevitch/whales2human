"""Offline regression tests for fetch_inputs.py (Python 3.11+, standard library only)."""

import hashlib
import io
import os
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("fetch_inputs.py")
DATA = b"verified audio"
SHA = hashlib.sha256(DATA).hexdigest()


class InterruptedResponse(io.BytesIO):
    def read(self, size=-1):
        if self.tell():
            raise OSError("interrupted transfer")
        return super().read(size)


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.out = self.root / "out"
        self.out.mkdir()
        self.dst = self.out / "a.flac"
        self.part = self.out / "a.flac.part"
        self.part.write_bytes(b"prior partial")
        self.seed = self.root / "seed"
        self.seed.mkdir()
        self.urlopen = self.enterContext(patch("urllib.request.urlopen"))
        self.urlopen.side_effect = lambda *a, **kw: io.BytesIO(DATA)
        self.enterContext(patch("time.sleep"))

    def fetch(self, *options, stems="a a a a"):
        manifest = self.root / "inputs.sha256"
        groups = self.root / "groups.txt"
        manifest.write_text("".join(
            f"{SHA} {s}.flac https://example.invalid/{s}.flac\n" for s in sorted(set(stems.split()))
        ))
        groups.write_text(f"reused_s63w group date tape {stems}\n")
        argv = [str(SCRIPT), str(manifest), str(groups), str(self.out), *map(str, options)]
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as result:
                runpy.run_path(str(SCRIPT), run_name="__main__")
        return result.exception.code, out.getvalue(), err.getvalue()

    def assert_output_files(self, files):
        expected = {"a.flac.part": b"prior partial", **files}
        self.assertEqual({p.name: p.read_bytes() for p in self.out.iterdir()}, expected)

    def test_mismatch_skips_download_and_continues(self):
        self.dst.write_bytes(b"original")
        code, out, err = self.fetch(stems="a b b b")
        self.assertEqual(code, 1)
        self.assertIn("MISMATCH a.flac", err)
        self.assertIn("bad=1", out)
        self.urlopen.assert_called_once()
        self.assertEqual(self.urlopen.call_args.args[0].full_url, "https://example.invalid/b.flac")
        self.assert_output_files({"a.flac": b"original", "b.flac": DATA})

    def test_failed_fetch_preserves_both_prior_files(self):
        (self.out / "b.flac").write_bytes(b"original")
        (self.out / "b.flac.part").write_bytes(b"another partial")
        self.urlopen.side_effect = lambda *a, **kw: InterruptedResponse(b"incomplete")
        code, _, err = self.fetch(stems="b a a a")
        self.assertEqual(code, 1)
        self.assertIn("MISMATCH b.flac", err)
        self.assertIn("interrupted transfer", err)
        self.assert_output_files({"b.flac": b"original", "b.flac.part": b"another partial"})

    def test_wrong_checksum_cleans_up(self):
        self.urlopen.side_effect = lambda *a, **kw: io.BytesIO(b"wrong bytes")
        code, _, err = self.fetch()
        self.assertEqual(code, 1)
        self.assertIn("SHA-256 mismatch", err)
        self.assert_output_files({})

    def test_download_after_invalid_seed(self):
        (self.seed / self.dst.name).write_bytes(b"wrong bytes")
        code, out, _ = self.fetch("--seed", self.seed)
        self.assertEqual(code, 0)
        self.assertIn("fetched=1", out)
        self.urlopen.assert_called_once()
        self.assert_output_files({"a.flac": DATA})

    def test_seed(self):
        (self.seed / self.dst.name).write_bytes(DATA)
        code, out, _ = self.fetch("--seed", self.seed)
        self.assertEqual(code, 0)
        self.assertIn("seeded=1", out)
        self.urlopen.assert_not_called()
        self.assert_output_files({"a.flac": DATA})

    def test_concurrent_creation_wins_for_download_and_seed(self):
        real_link = os.link

        def competing_link(src, dst):
            with Path(dst).open("xb") as other:
                other.write(b"concurrent writer")
            real_link(src, dst)

        (self.seed / self.dst.name).write_bytes(DATA)
        for options in [(), ("--seed", self.seed)]:
            with self.subTest(options=options), patch("os.link", side_effect=competing_link) as link:
                self.urlopen.reset_mock()
                code, _, err = self.fetch(*options)
                self.assertEqual(code, 1)
                self.assertIn("SKIP a.flac", err)
                link.assert_called_once()
                self.assertEqual(self.urlopen.call_count, 0 if options else 1)
                self.assert_output_files({"a.flac": b"concurrent writer"})
                self.dst.unlink()


if __name__ == "__main__":
    unittest.main()
