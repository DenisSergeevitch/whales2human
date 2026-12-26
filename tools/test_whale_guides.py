"""Offline unit tests for tools/check_whale_guides.py.

Usage:
    python3 -I tools/test_whale_guides.py
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import check_whale_guides as cwg  # noqa: E402


def _make_valid_repo(root: Path) -> Path:
    """Create a minimal synthetic repository with valid skills and targets."""
    (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")

    skills = root / ".agents" / "skills"
    for name, body in {
        "autoresearch": (
            "---\n"
            "name: autoresearch\n"
            'description: "Entry skill for synthetic repo."\n'
            "---\n\n"
            "# Autoresearch\n\n"
            "Route to [audit](../whale-data-audit/SKILL.md) and "
            "[acoustic](../whale-acoustic-validation/SKILL.md) and "
            "[docs](../../../docs/).\n"
        ),
        "whale-data-audit": (
            "---\n"
            "name: whale-data-audit\n"
            "description: Synthetic data audit skill.\n"
            "---\n\n"
            "# Whale data audit\n\n"
            "See [AGENTS](../../../AGENTS.md#section) and [guide](../../../docs/guide.md).\n"
        ),
        "whale-acoustic-validation": (
            "---\n"
            "name: whale-acoustic-validation\n"
            "description: Synthetic acoustic validation skill.\n"
            "---\n\n"
            "# Whale acoustic validation\n\n"
            "See [AGENTS](../../../AGENTS.md).\n"
        ),
        "extra-skill": (
            "---\n"
            "name: extra-skill\n"
            "description: Extra skill testing ignored link forms.\n"
            "metadata:\n"
            '  version: "1.0"\n'
            "---\n\n"
            "# Extra skill\n\n"
            "Valid [guide](../../../docs/guide.md#top), external "
            "[web](https://example.com/nope), pure [anchor](#extra-skill), "
            "placeholder [tmpl](<path/to/file.md>), glob [g]({dir}/*.md), "
            "and inline code `[ignored](missing-inline.md)`.\n\n"
            "```markdown\n"
            "[ignored-fence](missing-fence.md)\n"
            "```\n\n"
            "~~~\n"
            "[ignored-tilde](missing-tilde.md)\n"
            "~~~\n"
        ),
    }.items():
        sdir = skills / name
        sdir.mkdir(parents=True, exist_ok=True)
        (sdir / "SKILL.md").write_text(body, encoding="utf-8")

    return root


class WhaleGuidesTests(unittest.TestCase):
    def test_import_has_no_side_effects(self) -> None:
        res = subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                f"import sys; sys.path.insert(0, {str(TOOLS_DIR)!r}); import check_whale_guides",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertEqual(res.stderr, "")

    def test_valid_synthetic_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            out = io.StringIO()
            err = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 0, err.getvalue())
            self.assertEqual(err.getvalue(), "")
            self.assertIn("All 4 skills OK", out.getvalue())
            self.assertIn("Nine split, coverage and clock examples OK", out.getvalue())

    def test_missing_frontmatter_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            bad = root / ".agents" / "skills" / "extra-skill" / "SKILL.md"
            bad.write_text("# No frontmatter here\n\nBody text.\n", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("Missing opening YAML frontmatter delimiter", err.getvalue())

    def test_missing_description_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            bad = root / ".agents" / "skills" / "extra-skill" / "SKILL.md"
            bad.write_text("---\nname: extra-skill\n---\n\nBody text.\n", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("missing frontmatter 'description:'", err.getvalue())

    def test_mismatched_name_and_empty_body_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            bad = root / ".agents" / "skills" / "extra-skill" / "SKILL.md"
            bad.write_text(
                "---\nname: wrong-name\ndescription: Has desc.\n---\n\n   \n",
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("does not match directory", err.getvalue())
            self.assertIn("empty SKILL.md body", err.getvalue())

    def test_broken_relative_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            bad = root / ".agents" / "skills" / "extra-skill" / "SKILL.md"
            bad.write_text(
                "---\n"
                "name: extra-skill\n"
                "description: Broken link test.\n"
                "---\n\n"
                "See [missing](../../../no-such-file.md).\n",
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("broken relative link '../../../no-such-file.md'", err.getvalue())
            self.assertIn(":6:", err.getvalue())

    def test_escaping_relative_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            outside = Path(tmp).parent / "outside_sentinel.txt"
            bad = root / ".agents" / "skills" / "extra-skill" / "SKILL.md"
            bad.write_text(
                "---\n"
                "name: extra-skill\n"
                "description: Escaping link test.\n"
                "---\n\n"
                f"See [escape](../../../../{outside.name}).\n",
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("broken relative link", err.getvalue())

    def test_missing_whale_guide_routing_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _make_valid_repo(Path(tmp))
            entry = root / ".agents" / "skills" / "autoresearch" / "SKILL.md"
            entry.write_text(
                "---\n"
                "name: autoresearch\n"
                'description: "Missing routing."\n'
                "---\n\n"
                "Only routes to [acoustic](../whale-acoustic-validation/SKILL.md).\n",
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                rc = cwg.main(root)
            self.assertEqual(rc, 1)
            self.assertIn("Check discovery for whale-data-audit", err.getvalue())

    def test_disposition_examples(self) -> None:
        self.assertEqual(cwg.check_guide_examples(), [])
        self.assertEqual(cwg.disposition({"119"}, {"other"}, 100, 5), "timing possible")
        self.assertEqual(cwg.disposition({"119"}, {"119"}, 100, 5), "unresolved split")

    def test_live_repo_passes(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = cwg.main(REPO_ROOT)
        self.assertEqual(rc, 0, err.getvalue())
        self.assertEqual(err.getvalue(), "")
        self.assertIn("whale-data-audit OK", out.getvalue())
        self.assertIn("whale-acoustic-validation OK", out.getvalue())
        self.assertIn("All 8 skills OK", out.getvalue())

        cli = subprocess.run(
            [sys.executable, "-I", str(TOOLS_DIR / "check_whale_guides.py")],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(cli.returncode, 0, cli.stderr)


if __name__ == "__main__":
    unittest.main()
