"""Offline tests for check_skill_sources.py on a copy of the bundled skills. Run python3 -I tools/test_check_skill_sources.py."""
import hashlib
import io
import runpy
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_sources as css  # noqa: E402

SKILLS = css.HERE


class CheckSkillSources(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="skill sources ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.here = self.root / ".agents/skills"
        shutil.copytree(SKILLS, self.here)
        self.enterContext(patch.object(css, "HERE", self.here))
        self.manifest = self.here / "k-dense.sha256"
        self.lines = self.manifest.read_text().splitlines()

    def rejects(self, message, error=ValueError):
        with self.assertRaisesRegex(error, message), redirect_stdout(io.StringIO()):
            css.verify(None)

    def test_bad_manifests(self):
        first = self.lines[0]
        # A second name for the bundled license: its bytes match, so only the inventory rule can object.
        extra = first.replace("LICENSE.md", "skills/K-Dense-LICENSE.md")
        inventory = "^Check upstream inventory$"
        for name, lines, message in (
            ("same entry twice", [*self.lines, first], r"^LICENSE\.md$"),
            ("parent folder", [*self.lines[:-1], "0  skills/../secret.csv"], r"^skills/\.\./secret\.csv$"),
            ("absolute path", [*self.lines[:-1], "0  /etc/passwd"], "^/etc/passwd$"),
            ("empty line", [*self.lines, ""], "not enough values"),
            ("seven entries", self.lines[:-1], inventory),
            ("nine entries", [*self.lines, extra], inventory),
            ("eight entries, no license", [extra, *self.lines[1:]], inventory),
        ):
            with self.subTest(name):
                self.manifest.write_text("\n".join(lines) + "\n")
                self.rejects(message)

    def test_changed_or_missing_file(self):
        for name in ("K-Dense-LICENSE.md", "peer-review/assets/claim_evidence_matrix_template.csv",
                     "hypothesis-generation/assets/prediction_rival_matrix_template.csv"):
            path = self.here / name
            original = path.read_bytes()
            with self.subTest("changed", name=name):
                path.write_bytes(original + b"x")
                self.rejects(f"^Different bytes: .*{path.name}$")
            path.write_bytes(original)
        guide = self.here / "peer-review/SKILL.md"
        guide.unlink()
        self.rejects("peer-review/SKILL.md", FileNotFoundError)

    def test_guide_link_needs_the_pin_and_its_own_path(self):
        guide = self.here / "peer-review/SKILL.md"
        text, link = guide.read_text(), css.PIN + "/skills/peer-review"
        self.assertIn(link, text)
        for name, other in (
            ("wrong pin", "0" * 40 + "/skills/peer-review"),
            ("right pin, wrong skill", css.PIN + "/skills/paper-lookup"),
        ):
            with self.subTest(name):
                guide.write_text(text.replace(link, other))
                self.rejects(r"^Missing upstream link: skills/peer-review/SKILL\.md$")

    def test_command_line_with_and_without_upstream(self):
        # The original guides are not bundled, so stand-ins replace them in a toy upstream tree.
        upstream, lines = self.root / "upstream", []
        for line in self.lines:
            name = line.split()[1]
            local = self.here / ("K-Dense-LICENSE.md" if name == "LICENSE.md" else name.removeprefix("skills/"))
            data = b"original guide" if name.endswith("/SKILL.md") else local.read_bytes()
            (upstream / name).parent.mkdir(parents=True, exist_ok=True)
            (upstream / name).write_bytes(data)
            lines.append(f"{hashlib.sha256(data).hexdigest()}  {name}")
        self.manifest.write_text("\n".join(lines) + "\n")
        (self.root / "tools").mkdir()
        tool = shutil.copy(css.__file__, self.root / "tools")

        def command(*args):
            out = io.StringIO()
            with patch.object(sys, "argv", [tool, *args]), redirect_stdout(out):
                runpy.run_path(str(tool), run_name="__main__")
            return out.getvalue()

        self.assertEqual(command(), "Bundled assets and links OK. Upstream bytes unchecked.\n")
        self.assertEqual(command("--upstream", str(upstream)), "Bundled assets and links OK. Upstream bytes OK.\n")
        (upstream / "skills/paper-lookup/SKILL.md").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "^Different bytes: .*upstream/skills/paper-lookup/SKILL.md$"):
            command("--upstream", str(upstream))


if __name__ == "__main__":
    unittest.main()
