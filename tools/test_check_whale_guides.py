"""Stdlib-only offline unit tests for tools/check_whale_guides.py.

Usage:
    python3 -I tools/test_check_whale_guides.py
    python3 -m unittest discover -s tools -p 'test_check_whale_guides.py' -v
"""
from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
import check_whale_guides as cwg  # noqa: E402

TOOL_PATH = TOOLS_DIR / "check_whale_guides.py"

VALID_AUTORESEARCH = (
    "---\n"
    "name: autoresearch\n"
    'description: "Synthetic autoresearch skill for unit tests."\n'
    "---\n\n"
    "# Autoresearch\n\n"
    "Route to [audit](../whale-data-audit/SKILL.md) and "
    "[validation](../whale-acoustic-validation/SKILL.md).\n"
)

VALID_AUDIT = (
    "---\n"
    "name: whale-data-audit\n"
    "description: Synthetic data audit skill.\n"
    "---\n\n"
    "# Whale data audit\n\n"
    "Check [sources](../../../SOURCES.md).\n"
)

VALID_ACOUSTIC = (
    "---\n"
    "name: whale-acoustic-validation\n"
    "description: Synthetic acoustic validation skill.\n"
    "---\n\n"
    "# Whale acoustic validation\n"
)


def _build_valid_tree(base: Path) -> Path:
    """Create a minimal valid repository tree with bundled skills under base/repo."""
    root = base / "repo"
    skills = root / ".agents" / "skills"
    (root / "SOURCES.md").parent.mkdir(parents=True, exist_ok=True)
    (root / "SOURCES.md").write_text("# Sources\n", encoding="utf-8")
    (skills / "LICENSE.md").parent.mkdir(parents=True, exist_ok=True)
    (skills / "LICENSE.md").write_text("MIT\n", encoding="utf-8")

    files = {
        skills / "autoresearch" / "SKILL.md": VALID_AUTORESEARCH,
        skills / "whale-data-audit" / "SKILL.md": VALID_AUDIT,
        skills / "whale-acoustic-validation" / "SKILL.md": VALID_ACOUSTIC,
        skills / "helper-guide" / "SKILL.md": (
            "---\n"
            "name: helper-guide\n"
            "description: Helper guide with bundled reference and asset.\n"
            "---\n\n"
            "# Helper guide\n\n"
            "See [notes](references/notes.md), [asset](assets/template.csv), "
            "and [autoresearch](../autoresearch/SKILL.md).\n"
        ),
        skills / "helper-guide" / "references" / "notes.md": (
            "# Notes\n\nBack to [skill](../SKILL.md) or [root](../../../../SOURCES.md).\n"
        ),
        skills / "helper-guide" / "assets" / "template.csv": "col1,col2\n1,2\n",
    }
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


class TestCheckWhaleGuides(unittest.TestCase):
    def test_live_repo_smoke(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            cwg.check_guides(cwg.ROOT)
            cwg.check_examples()
        lines = buf.getvalue().splitlines()
        self.assertIn("autoresearch OK", lines)
        self.assertIn("whale-data-audit OK", lines)
        self.assertIn("whale-acoustic-validation OK", lines)
        self.assertEqual(lines[-1], "Nine split, coverage and clock examples OK")

    def test_cli_isolated_smoke(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-I", str(TOOL_PATH)],
            cwd=cwg.ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        lines = proc.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 9)
        self.assertEqual(lines[-1], "Nine split, coverage and clock examples OK")

    def test_valid_synthetic_skill_tree_passes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whale_guides_ok_") as tmp:
            root = _build_valid_tree(Path(tmp).resolve())
            buf = io.StringIO()
            with redirect_stdout(buf):
                cwg.check_guides(root)
            self.assertEqual(
                buf.getvalue().splitlines(),
                [
                    "autoresearch OK",
                    "helper-guide OK",
                    "whale-acoustic-validation OK",
                    "whale-data-audit OK",
                ],
            )

    def test_missing_or_malformed_frontmatter_fails(self) -> None:
        bad_frontmatters = [
            ("missing opening delimiter", "# No frontmatter\nname: helper-guide\ndescription: x\n"),
            ("leading blank line", "\n---\nname: helper-guide\ndescription: valid\n---\n"),
            ("wrong skill name", "---\nname: other-guide\ndescription: valid\n---\n"),
            ("name prefix mismatch", "---\nname: helper-guide-2\ndescription: valid\n---\n"),
            ("missing description", "---\nname: helper-guide\nlicense: MIT\n---\n"),
            ("blank description", "---\nname: helper-guide\ndescription:   \n---\n"),
            ("empty double-quoted description", '---\nname: helper-guide\ndescription: ""\n---\n'),
            ("empty single-quoted description", "---\nname: helper-guide\ndescription: ''\n---\n"),
            ("folded block scalar >", "---\nname: helper-guide\ndescription: >\n  folded\n---\n"),
            ("literal block scalar |", "---\nname: helper-guide\ndescription: |\n  literal\n---\n"),
            ("comment in description", "---\nname: helper-guide\ndescription: # comment\n---\n"),
        ]
        for label, content in bad_frontmatters:
            with self.subTest(label):
                with tempfile.TemporaryDirectory(prefix="whale_guides_fm_") as tmp:
                    root = _build_valid_tree(Path(tmp).resolve())
                    skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                    skill_md.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, r"Check name and description of helper-guide"), redirect_stdout(io.StringIO()):
                        cwg.check_guides(root)

        with self.subTest("missing SKILL.md"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_noskill_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                (root / ".agents" / "skills" / "helper-guide" / "SKILL.md").unlink()
                with self.assertRaises(FileNotFoundError), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

    def test_broken_relative_links_fail(self) -> None:
        with self.subTest("broken link in SKILL.md"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_lnk1_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                skill_md.write_text(
                    skill_md.read_text(encoding="utf-8") + "\nSee [missing](no-such.md).\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, r"helper-guide/SKILL\.md link no-such\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

        with self.subTest("broken link in bundled doc"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_lnk2_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                notes_md = root / ".agents" / "skills" / "helper-guide" / "references" / "notes.md"
                notes_md.write_text(
                    notes_md.read_text(encoding="utf-8") + "\nSee [broken](../missing-ref.md).\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, r"references/notes\.md link \.\./missing-ref\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

        with self.subTest("path traversal outside repo root fails even if target exists"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_esc_") as tmp:
                base = Path(tmp).resolve()
                root = _build_valid_tree(base)
                (base / "outside.md").write_text("# Outside\n", encoding="utf-8")
                skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                skill_md.write_text(
                    skill_md.read_text(encoding="utf-8") + "\nSee [escape](../../../../outside.md).\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, r"link \.\./\.\./\.\./\.\./outside\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

        with self.subTest("broken relative link with anchor fragment"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_frag_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                skill_md.write_text(
                    skill_md.read_text(encoding="utf-8") + "\nSee [bad](missing.md#sec).\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, r"link missing\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

    def test_broken_or_missing_autoresearch_routing_fails(self) -> None:
        for missing_target in ("whale-data-audit", "whale-acoustic-validation"):
            with self.subTest(f"missing routing link to {missing_target}"):
                with tempfile.TemporaryDirectory(prefix="whale_guides_route_") as tmp:
                    root = _build_valid_tree(Path(tmp).resolve())
                    entry = root / ".agents" / "skills" / "autoresearch" / "SKILL.md"
                    text = entry.read_text(encoding="utf-8").replace(
                        f"../{missing_target}/SKILL.md",
                        f"../other-skill/SKILL.md",
                    )
                    entry.write_text(text, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, f"Check discovery for {missing_target}"):
                        cwg.check_guides(root)

        with self.subTest("routing link points to removed sibling skill"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_sib_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                target = root / ".agents" / "skills" / "whale-data-audit" / "SKILL.md"
                target.unlink()
                with self.assertRaisesRegex(ValueError, r"autoresearch/SKILL\.md link \.\./whale-data-audit/SKILL\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

        with self.subTest("missing autoresearch entrypoint"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_noauto_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                (root / ".agents" / "skills" / "autoresearch" / "SKILL.md").unlink()
                with self.assertRaises(FileNotFoundError):
                    cwg.check_guides(root)

    def test_anchor_external_urls_and_code_fenced_links(self) -> None:
        with self.subTest("anchors, external URLs, and valid fenced links pass"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_ext_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                skill_md.write_text(
                    "---\n"
                    "name: helper-guide\n"
                    "description: Edge-case link coverage.\n"
                    "---\n\n"
                    "# Edge cases\n\n"
                    "Anchor [self](#edge-cases), fragment [notes](references/notes.md#notes), "
                    "HTTP [http](http://example.invalid/missing.md), "
                    "and HTTPS [https](https://example.invalid/missing.md#frag).\n\n"
                    "```markdown\n"
                    "[fenced valid](references/notes.md)\n"
                    "[fenced external](https://example.invalid/doc)\n"
                    "[fenced anchor](#edge-cases)\n"
                    "```\n",
                    encoding="utf-8",
                )
                buf = io.StringIO()
                with redirect_stdout(buf):
                    cwg.check_guides(root)
                self.assertIn("helper-guide OK", buf.getvalue().splitlines())

        with self.subTest("code-fenced broken relative link is checked in raw markdown"):
            with tempfile.TemporaryDirectory(prefix="whale_guides_fenced_") as tmp:
                root = _build_valid_tree(Path(tmp).resolve())
                skill_md = root / ".agents" / "skills" / "helper-guide" / "SKILL.md"
                skill_md.write_text(
                    skill_md.read_text(encoding="utf-8")
                    + "\n```markdown\n[fenced missing](does-not-exist.md)\n```\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(ValueError, r"link does-not-exist\.md"), redirect_stdout(io.StringIO()):
                    cwg.check_guides(root)

    def test_disposition_categories_and_precedence(self) -> None:
        self.assertEqual(cwg.disposition(set(), {"b"}, 100, 5), "unresolved split")
        self.assertEqual(cwg.disposition({"a"}, set(), 100, 5), "unresolved split")
        self.assertEqual(cwg.disposition({"a"}, {"a"}, 100, 5, covered=False), "unresolved split")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, 100, 5, covered=False, underway=True), "unknown follow-up")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, 100, 5, underway=True, direct=False), "already moving")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, -10, 0, direct=False), "unverified path")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, -6, 5), "too early")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, -5, 5), "uncertain order")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, 5, 5), "uncertain order")
        self.assertEqual(cwg.disposition({"a"}, {"b"}, 6, 5), "timing possible")


if __name__ == "__main__":
    unittest.main()
