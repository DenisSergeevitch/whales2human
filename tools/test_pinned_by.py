"""python3 -I tools/test_pinned_by.py    needs git. A throwaway repository stands in for this one."""
import hashlib
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().with_name("pinned_by.py"))
TOOL = runpy.run_path(SCRIPT)
OLD, NEW = b"id\n1\n", b"id\n1\n2\n"
PIN = hashlib.sha256(OLD).hexdigest()
BLOB = hashlib.sha1(b"blob %d\0" % len(OLD) + OLD).hexdigest()
PINS, ADD, SAFE, BY_BLOB = ("pin the old version", "as_published, needs a row in PUBLISHED", "safe (as_published)",
                             "git blob id (safe if it reads the file from history)")


def git(folder, *args):
    command = ["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t", "-c", "commit.gpgsign=false",
               "-c", "core.autocrlf=false", *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


class PinnedBy(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        git(self.repo, "init", "-q")
        self.write("tools/shared.csv", OLD)
        self.write("experiments/a/run.py", f"PIN = '{PIN}'\n")
        self.write("experiments/b/inputs.sha256", f"{PIN}  ../../tools/shared.csv\n")
        self.write("experiments/b/check.py", "open('inputs.sha256')\n")
        self.write("experiments/c/run.py", f"BLOB = '{BLOB}'\n")
        self.write("experiments/d/page.md", PIN)
        self.write("experiments/d/result.json", PIN)
        self.write("experiments/d/long.py", f"X = '{PIN}0'\n")        # a longer string is another one
        self.write("experiments/own/shared.csv", OLD)
        self.write("experiments/own/run.py", f"PIN = '{PIN}'\n")
        self.base = self.commit()
        git(self.repo, "branch", "start")

    def write(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode())

    def commit(self):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "x")
        return git(self.repo, "rev-parse", "HEAD")

    def pinners(self, *args):
        return TOOL["pinners"](str(self.repo), *args)

    def shared(self, *args):
        return next(r for r in self.pinners(*args) if r[0] == "tools/shared.csv")

    def test_a_changed_file_lists_programs_and_lists_elsewhere(self):
        self.write("tools/shared.csv", NEW)                                # not committed
        ((path, status, sha, groups, own, other),) = self.pinners("start")
        self.assertEqual((path, status, sha, own, other), ("tools/shared.csv", "changed", PIN, 0, 1))
        self.assertEqual(groups[PINS], ["experiments/a/run.py", "experiments/b/inputs.sha256, named in check.py",
                                         "experiments/own/run.py"])
        self.assertEqual(groups[BY_BLOB], ["experiments/c/run.py"])

    def test_a_study_folder_keeps_its_own_pins_to_itself(self):
        self.write("experiments/own/shared.csv", NEW)
        self.commit()
        ((_, _, _, groups, own, _),) = self.pinners("start")
        self.assertEqual(own, 1)
        self.assertNotIn("experiments/own/run.py", groups[PINS])

    def test_a_page_is_a_list_only_with_checksum_rows_that_a_program_reads(self):
        self.write("experiments/e/plan.md", f"# Plan\n\n{PIN}  tools/shared.csv\n")
        self.write("experiments/e/run.py", "open('plan.md')\n")
        self.commit()
        self.write("tools/shared.csv", NEW)
        self.assertIn("experiments/e/plan.md, named in run.py", self.shared("start")[3][PINS])

    def test_as_published_is_safe_only_with_its_row(self):
        self.write("experiments/a/run.py", f"from as_published import as_published\nPIN = '{PIN}'\n")
        self.write("tools/shared.csv", NEW)
        self.write("tools/as_published.py", "PUBLISHED = {}\n")
        self.assertEqual(self.shared("start")[3][ADD], ["experiments/a/run.py"])
        self.write("tools/as_published.py", f'PUBLISHED = {{\n    "{PIN}": ("tools/shared.csv", "{BLOB}"),\n}}\n')
        self.assertEqual(self.shared("start")[3][SAFE], ["experiments/a/run.py"])

    def test_another_commit_without_checking_it_out(self):
        git(self.repo, "checkout", "-qb", "other")
        (self.repo / "tools/shared.csv").unlink()
        self.write("experiments/a/run.py", "PIN = 'repaired'\n")
        head = self.commit()
        git(self.repo, "checkout", "-q", "start")
        _, status, _, groups, _, _ = self.shared("start", head)
        self.assertEqual(status, "deleted")
        self.assertEqual(groups[PINS], ["experiments/b/inputs.sha256, named in check.py", "experiments/own/run.py"])

    def test_paths_alone_and_many_digests(self):
        ((_, status, _, groups, _, _),) = self.pinners(None, None, ["tools/shared.csv"])
        self.assertEqual(status, "unchanged")
        self.assertEqual(len(groups[PINS]), 3)
        TOOL["holders"].__globals__["MANY"] = 0                            # one pass for all digests
        self.addCleanup(TOOL["holders"].__globals__.__setitem__, "MANY", 40)
        self.assertEqual(self.pinners(None, None, ["tools/shared.csv"])[0][3], groups)

    def test_paths_from_a_subfolder_and_absolute_paths(self):
        for path in ("../../tools/shared.csv", str(self.repo / "tools/shared.csv")):
            command = [sys.executable, "-I", SCRIPT, path]
            out = subprocess.run(command, cwd=self.repo / "experiments/a", check=True, capture_output=True, text=True).stdout
            self.assertIn("tools/shared.csv  (base", out)
            self.assertIn("    experiments/a/  1: run.py\n", out)

    def test_readme_and_results_beside_a_listed_program_are_not_holders(self):
        for name in ("a/README.md", "a/results.json"):
            self.write(f"experiments/{name}", f"{PIN}  tools/shared.csv\n")
        self.write("experiments/a/run.py", f"PIN = '{PIN}'  # README.md results.json\n")
        self.commit()
        self.write("tools/shared.csv", NEW)
        _, _, _, groups, _, other = self.shared("start")
        self.assertEqual([h for h in groups[PINS] if h.startswith("experiments/a/")], ["experiments/a/run.py"])
        self.assertEqual(other, 3)

    def test_a_new_file_and_an_unchanged_branch_say_nothing(self):
        self.assertEqual(self.pinners("start"), [])
        self.write("tools/new.csv", NEW)
        self.commit()
        self.assertEqual(self.pinners("start"), [])

    def lose(self, data):
        """Take one file version out of the repository, as in a partial clone that cannot fetch it"""
        name = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        (self.repo / ".git/objects" / name[:2] / name[2:]).unlink()

    def test_a_changed_file_that_git_cannot_read_is_not_a_new_file(self):
        self.write("tools/shared.csv", NEW)
        head = self.commit()
        self.lose(OLD)
        for args in (("start",), ("start", head)):
            with self.assertRaisesRegex(SystemExit, "shared.csv"):
                self.pinners(*args)

    def test_a_holder_that_git_cannot_read_is_not_passed_over(self):
        self.write("tools/shared.csv", NEW)
        head = self.commit()
        self.lose(f"PIN = '{PIN}'\n".encode())
        with self.assertRaisesRegex(SystemExit, "run.py"):
            self.pinners("start", head)

    def test_a_partial_clone_is_not_filled_from_its_remote(self):
        self.write("tools/shared.csv", NEW)
        self.commit()
        git(self.repo, "config", "uploadpack.allowFilter", "true")
        git(self.repo, "clone", "-q", "--no-checkout", "--filter=blob:none", self.repo.as_uri(), "partial")
        clone = self.repo / "partial"

        def missing():
            return [o for o in git(clone, "rev-list", "--objects", "--missing=print", "HEAD").split("\n") if o[:1] == "?"]

        before = missing()
        self.assertTrue(before)
        with self.assertRaisesRegex(SystemExit, "shared.csv"):
            TOOL["pinners"](str(clone), "HEAD~1", "HEAD")
        self.assertEqual(missing(), before)
        for ref in ("HEAD~1", "HEAD"):                                     # both versions are there, the holders are not
            git(clone, "cat-file", "blob", f"{ref}:tools/shared.csv")
        before = missing()
        with self.assertRaisesRegex(SystemExit, "unable to read"):
            TOOL["pinners"](str(clone), "HEAD~1", "HEAD")
        self.assertEqual(missing(), before)

    def test_the_index_is_not_written(self):
        index = self.repo / ".git/index"
        before = index.read_bytes()
        (self.repo / "tools/shared.csv").write_bytes(OLD)
        os.utime(self.repo / "tools/shared.csv", (1, 1))
        self.assertEqual(self.pinners("start"), [])
        self.assertEqual(index.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
