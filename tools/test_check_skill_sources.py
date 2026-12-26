"""Offline stdlib unit tests for tools/check_skill_sources.py.

Usage:
    python3 -I tools/test_check_skill_sources.py [-v]
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_sources as css

TOOL = Path(__file__).resolve().with_name("check_skill_sources.py")
REPO_ROOT = Path(__file__).resolve().parents[1]

SKILL_NAMES = (
    "hypothesis-generation",
    "scientific-critical-thinking",
    "statistical-power",
    "paper-lookup",
    "peer-review",
)
ASSET_NAMES = (
    "skills/hypothesis-generation/assets/prediction_rival_matrix_template.csv",
    "skills/peer-review/assets/claim_evidence_matrix_template.csv",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_fixture(root: Path, *, with_upstream: bool = False) -> tuple[Path, Path | None]:
    """Create a valid synthetic bundled skills tree and optional upstream tree."""
    skills_dir = root / "bundled"
    skills_dir.mkdir(parents=True, exist_ok=True)
    upstream_dir = (root / "upstream") if with_upstream else None
    if upstream_dir is not None:
        upstream_dir.mkdir(parents=True, exist_ok=True)

    manifest_lines: list[str] = []

    license_bytes = b"MIT License\nCopyright (c) K-Dense\n"
    (skills_dir / "K-Dense-LICENSE.md").write_bytes(license_bytes)
    manifest_lines.append(f"{sha256_bytes(license_bytes)}  LICENSE.md")
    if upstream_dir is not None:
        (upstream_dir / "LICENSE.md").write_bytes(license_bytes)

    for skill in SKILL_NAMES:
        rel_upstream = f"skills/{skill}/SKILL.md"
        upstream_bytes = f"# Upstream {skill}\nOriginal text.\n".encode("utf-8")
        # Local SKILL.md is an adaptation: different bytes, contains pinned upstream link.
        adapted_text = (
            f"# Adapted {skill}\n"
            f"Source: https://github.com/K-Dense-AI/scientific-agent-skills/tree/"
            f"{css.PIN}/skills/{skill}\n"
        )
        local_path = skills_dir / skill / "SKILL.md"
        local_path.parent.mkdir(parents=True, exist_ok=True)
        local_path.write_text(adapted_text, encoding="utf-8")
        manifest_lines.append(f"{sha256_bytes(upstream_bytes)}  {rel_upstream}")
        if upstream_dir is not None:
            up_path = upstream_dir / rel_upstream
            up_path.parent.mkdir(parents=True, exist_ok=True)
            up_path.write_bytes(upstream_bytes)

    for rel_asset in ASSET_NAMES:
        asset_bytes = f"col1,col2\n{rel_asset},ok\n".encode("utf-8")
        local_asset = skills_dir / Path(rel_asset).relative_to("skills")
        local_asset.parent.mkdir(parents=True, exist_ok=True)
        local_asset.write_bytes(asset_bytes)
        manifest_lines.append(f"{sha256_bytes(asset_bytes)}  {rel_asset}")
        if upstream_dir is not None:
            up_asset = upstream_dir / rel_asset
            up_asset.parent.mkdir(parents=True, exist_ok=True)
            up_asset.write_bytes(asset_bytes)

    (skills_dir / "k-dense.sha256").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    return skills_dir, upstream_dir


class CheckHelperTests(unittest.TestCase):
    def test_check_matching_digest_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.txt"
            data = b"hello world\n"
            p.write_bytes(data)
            css.check(p, sha256_bytes(data))

    def test_check_mismatched_digest_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.txt"
            p.write_bytes(b"actual bytes\n")
            with self.assertRaisesRegex(ValueError, "Different bytes:"):
                css.check(p, "0" * 64)

    def test_check_missing_file_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                css.check(Path(tmp) / "missing.txt", "0" * 64)


class VerifySyntheticTests(unittest.TestCase):
    def test_valid_bundled_only_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp), with_upstream=False)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                css.verify(None, here=skills_dir)
            self.assertEqual(
                buf.getvalue().strip(),
                "Bundled assets and links OK. Upstream bytes unchecked.",
            )

    def test_valid_with_upstream_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, upstream_dir = build_fixture(Path(tmp), with_upstream=True)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                css.verify(upstream_dir, here=skills_dir)
            self.assertEqual(
                buf.getvalue().strip(),
                "Bundled assets and links OK. Upstream bytes OK.",
            )

    def test_bundled_license_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            (skills_dir / "K-Dense-LICENSE.md").write_bytes(b"tampered license\n")
            with self.assertRaisesRegex(ValueError, "Different bytes:"):
                css.verify(None, here=skills_dir)

    def test_bundled_asset_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            csv_path = skills_dir / "hypothesis-generation" / "assets" / "prediction_rival_matrix_template.csv"
            csv_path.write_bytes(b"col1,col2\ntampered,bad\n")
            with self.assertRaisesRegex(ValueError, "Different bytes:"):
                css.verify(None, here=skills_dir)

    def test_upstream_byte_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, upstream_dir = build_fixture(Path(tmp), with_upstream=True)
            assert upstream_dir is not None
            (upstream_dir / "skills" / "paper-lookup" / "SKILL.md").write_bytes(b"altered upstream\n")
            with self.assertRaisesRegex(ValueError, "Different bytes:"):
                css.verify(upstream_dir, here=skills_dir)

    def test_upstream_missing_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, upstream_dir = build_fixture(Path(tmp), with_upstream=True)
            assert upstream_dir is not None
            (upstream_dir / "LICENSE.md").unlink()
            with self.assertRaises(FileNotFoundError):
                css.verify(upstream_dir, here=skills_dir)

    def test_missing_bundled_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            (skills_dir / "peer-review" / "SKILL.md").unlink()
            with self.assertRaises(FileNotFoundError):
                css.verify(None, here=skills_dir)

    def test_missing_manifest_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            (skills_dir / "k-dense.sha256").unlink()
            with self.assertRaises(FileNotFoundError):
                css.verify(None, here=skills_dir)

    def test_missing_upstream_link_in_skill_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            (skills_dir / "statistical-power" / "SKILL.md").write_text(
                "# Adapted statistical-power\nNo upstream pin here.\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                ValueError,
                r"Missing upstream link: skills/statistical-power/SKILL\.md",
            ):
                css.verify(None, here=skills_dir)

    def test_wrong_pin_in_skill_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            wrong_pin = "0" * len(css.PIN)
            (skills_dir / "peer-review" / "SKILL.md").write_text(
                f"# Adapted\nhttps://example.com/{wrong_pin}/skills/peer-review\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                ValueError,
                r"Missing upstream link: skills/peer-review/SKILL\.md",
            ):
                css.verify(None, here=skills_dir)

    def test_duplicate_manifest_entry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines.append(lines[0])
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "LICENSE.md"):
                css.verify(None, here=skills_dir)

    def test_path_traversal_entry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines[-1] = f"{'a' * 64}  skills/../K-Dense-LICENSE.md"
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"\.\."):
                css.verify(None, here=skills_dir)

    def test_absolute_path_entry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines[-1] = f"{'a' * 64}  /etc/passwd"
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "/etc/passwd"):
                css.verify(None, here=skills_dir)

    def test_non_skills_prefix_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines[-1] = f"{'a' * 64}  other/template.csv"
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                css.verify(None, here=skills_dir)

    def test_malformed_manifest_line_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            manifest.write_text(manifest.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                css.verify(None, here=skills_dir)

    def test_fewer_than_eight_entries_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()[:-1]
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Check upstream inventory"):
                css.verify(None, here=skills_dir)

    def test_more_than_eight_entries_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            extra_bytes = b"extra,csv\n1,2\n"
            extra_rel = "skills/peer-review/assets/extra.csv"
            extra_local = skills_dir / "peer-review" / "assets" / "extra.csv"
            extra_local.write_bytes(extra_bytes)
            manifest = skills_dir / "k-dense.sha256"
            lines = manifest.read_text(encoding="utf-8").splitlines()
            lines.append(f"{sha256_bytes(extra_bytes)}  {extra_rel}")
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Check upstream inventory"):
                css.verify(None, here=skills_dir)

    def test_eight_entries_without_license_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, _ = build_fixture(Path(tmp))
            extra_bytes = b"extra,csv\n1,2\n"
            extra_rel = "skills/peer-review/assets/extra.csv"
            (skills_dir / "peer-review" / "assets" / "extra.csv").write_bytes(extra_bytes)
            manifest = skills_dir / "k-dense.sha256"
            lines = [
                ln for ln in manifest.read_text(encoding="utf-8").splitlines()
                if not ln.endswith(" LICENSE.md")
            ]
            lines.append(f"{sha256_bytes(extra_bytes)}  {extra_rel}")
            self.assertEqual(len(lines), 8)
            manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Check upstream inventory"):
                css.verify(None, here=skills_dir)


class CliAndLiveRepoTests(unittest.TestCase):
    def test_main_entry_point_synthetic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skills_dir, upstream_dir = build_fixture(Path(tmp), with_upstream=True)
            assert upstream_dir is not None
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = css.main(["--upstream", str(upstream_dir)], here=skills_dir)
            self.assertEqual(rc, 0)
            self.assertIn("Upstream bytes OK.", buf.getvalue())

    def test_live_repo_verify_passes(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            css.verify(None)
        self.assertEqual(
            buf.getvalue().strip(),
            "Bundled assets and links OK. Upstream bytes unchecked.",
        )

    def test_live_repo_cli_exit_zero(self) -> None:
        res = subprocess.run(
            [sys.executable, "-I", str(TOOL)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(
            res.stdout.strip(),
            "Bundled assets and links OK. Upstream bytes unchecked.",
        )

    def test_cli_missing_upstream_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [sys.executable, "-I", str(TOOL), "--upstream", tmp],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0)

    def test_cli_unknown_flag_exits_two(self) -> None:
        res = subprocess.run(
            [sys.executable, "-I", str(TOOL), "--not-a-flag"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
