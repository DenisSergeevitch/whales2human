"""Offline stdlib-only unit tests for tools/pinned_by_history.py.

Runs against synthetic temporary git repositories and never touches the real
repository or the network.

Usage:
    python3 -I tools/test_pinned_by_history.py
    python3 -m unittest discover -s tools -p 'test_pinned_by_history.py' -v
"""
from __future__ import annotations

import atexit
import csv
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import pinned_by_history as pbh  # noqa: E402

CSV_HEADER = [
    "repair",
    "program",
    "repaired",
    "state",
    "named_planned_rule",
    "named_with_pages",
    "first_group",
    "merge_held_at_the_time",
]

_MODULE_HOOKS_DIR: tempfile.TemporaryDirectory[str] | None = None
_MODULE_ENV_BACKUP: dict[str, str] | None = None
_MODULE_TOOL_ENV_BACKUP: dict[str, str] | None = None


def _cleanup_hooks_dir() -> None:
    global _MODULE_HOOKS_DIR
    if _MODULE_HOOKS_DIR is not None:
        _MODULE_HOOKS_DIR.cleanup()
        _MODULE_HOOKS_DIR = None


atexit.register(_cleanup_hooks_dir)


def _ensure_hooks_dir() -> str:
    global _MODULE_HOOKS_DIR
    if _MODULE_HOOKS_DIR is None:
        _MODULE_HOOKS_DIR = tempfile.TemporaryDirectory(prefix="pinned_history_hooks_")
    return _MODULE_HOOKS_DIR.name


def _isolated_git_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    """Return an env stripped of inherited GIT_* overrides and isolated from global config/hooks."""
    src = os.environ if base_env is None else base_env
    env = {k: v for k, v in src.items() if not k.startswith("GIT_")}
    env.update(
        {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_COUNT": "2",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": _ensure_hooks_dir(),
            "GIT_CONFIG_KEY_1": "init.templateDir",
            "GIT_CONFIG_VALUE_1": "",
        }
    )
    return env


def _tool_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    env = _isolated_git_env(base_env)
    env["LC_ALL"] = "C"
    env["GIT_NO_LAZY_FETCH"] = "1"
    return env


def setUpModule() -> None:
    global _MODULE_ENV_BACKUP, _MODULE_TOOL_ENV_BACKUP
    if _MODULE_ENV_BACKUP is None:
        _MODULE_ENV_BACKUP = os.environ.copy()
    if _MODULE_TOOL_ENV_BACKUP is None:
        _MODULE_TOOL_ENV_BACKUP = dict(pbh.tool["ENV"])
    isolated = _isolated_git_env(_MODULE_ENV_BACKUP)
    os.environ.clear()
    os.environ.update(isolated)
    pbh.tool["ENV"].clear()
    pbh.tool["ENV"].update(_tool_env(isolated))
    pbh.SEEN.clear()


def tearDownModule() -> None:
    global _MODULE_ENV_BACKUP, _MODULE_TOOL_ENV_BACKUP
    if _MODULE_ENV_BACKUP is not None:
        os.environ.clear()
        os.environ.update(_MODULE_ENV_BACKUP)
        _MODULE_ENV_BACKUP = None
    if _MODULE_TOOL_ENV_BACKUP is not None:
        pbh.tool["ENV"].clear()
        pbh.tool["ENV"].update(_MODULE_TOOL_ENV_BACKUP)
        _MODULE_TOOL_ENV_BACKUP = None
    pbh.SEEN.clear()
    _cleanup_hooks_dir()


def _git_env(date: str = "2027-01-02T12:00:00Z") -> dict[str, str]:
    env = _isolated_git_env()
    env.update(
        {
            "GIT_AUTHOR_NAME": "Test User",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test User",
            "GIT_COMMITTER_EMAIL": "test@example.com",
            "GIT_AUTHOR_DATE": date,
            "GIT_COMMITTER_DATE": date,
        }
    )
    return env


def _run_git(
    repo: Path,
    *args: str,
    date: str = "2027-01-02T12:00:00Z",
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
        cwd=repo,
        env=_git_env(date),
        capture_output=True,
        text=True,
        check=check,
    )


def _write_files(repo: Path, files: dict[str, bytes | str | None]) -> None:
    for rel, content in files.items():
        path = repo / rel
        if content is None:
            if path.exists():
                path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            data = content if isinstance(content, bytes) else content.encode("utf-8")
            path.write_bytes(data)


def _init_repo(
    repo: Path,
    files: dict[str, bytes | str],
    date: str = "2027-01-02T10:00:00Z",
) -> str:
    _run_git(repo, "init", "-q", "-b", "main", date=date)
    _write_files(repo, files)
    _run_git(repo, "add", "-A", date=date)
    _run_git(repo, "commit", "-qm", "Base commit", date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _commit_files(
    repo: Path,
    files: dict[str, bytes | str | None],
    message: str,
    date: str = "2027-01-02T11:00:00Z",
) -> str:
    _write_files(repo, files)
    _run_git(repo, "add", "-A", date=date)
    _run_git(repo, "commit", "-m", message, date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _make_merge_commit(
    repo: Path,
    branch: str,
    files: dict[str, bytes | str | None],
    message: str,
    date: str = "2027-01-02T12:00:00Z",
) -> str:
    _run_git(repo, "checkout", "-b", branch, date=date)
    _commit_files(repo, files, f"{message} (branch)", date=date)
    _run_git(repo, "checkout", "main", date=date)
    _run_git(repo, "merge", "--no-ff", "-m", message, branch, date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class TestPureHelpers(unittest.TestCase):
    def setUp(self) -> None:
        pbh.SEEN.clear()
        self.addCleanup(pbh.SEEN.clear)

    def test_constants_and_hex_pattern(self) -> None:
        self.assertEqual(
            set(pbh.REPAIRS),
            {4047, 4507, 5469, 5581},
        )
        self.assertIn("tools/known-faults.csv", pbh.SHARED)
        self.assertIn("experiments/inputs.sha256", pbh.SHARED)

        sha1 = "a" * 40
        sha256 = "0123456789abcdef" * 4
        sample = (
            f"ok1='{sha1}' ok2={sha256}\n"
            f"short={'b' * 39} mid={'c' * 45} mid63={'d' * 63} long={'e' * 65}\n"
            f"upper={'A' * 40} {'F' * 64}\n"
        ).encode("utf-8")
        self.assertEqual(pbh.HEX.findall(sample), [sha1.encode(), sha256.encode()])

    def test_digests_returns_sha256_and_git_blob_id(self) -> None:
        for payload in (b"", b"id\n1\n", b"\x00\xffbinary\n"):
            with self.subTest(payload=payload):
                self.assertEqual(
                    pbh.digests(payload),
                    {_sha256(payload), _blob_id(payload)},
                )

    def test_held_in_regular_markdown_and_missing_files(self) -> None:
        sha_a = "1" * 64
        sha_b = "2" * 64
        blob_a = "3" * 40
        blobs = {
            "ref:code.py": f"PIN = '{sha_a}'\nBLOB = '{blob_a}'\nUPPER = '{'A' * 64}'\n".encode(),
            "ref:plan.md": (
                "# Plan\n"
                f"{sha_a}  tools/known-faults.csv\n"
                f"{sha_b} tools/single-space.csv\n"
                f"  {sha_b}  indented.csv\n"
                f"{blob_a}  blob-at-line-start.csv\n"
                f"inline {sha_b} in prose\n"
            ).encode(),
            "ref:empty.md": b"# Empty\nNo checksum rows.\n",
        }
        with unittest.mock.patch.object(pbh, "blob", side_effect=lambda spec: blobs.get(spec)):
            self.assertEqual(pbh.held_in("ref", "code.py"), {sha_a, blob_a})
            self.assertEqual(pbh.held_in("ref", "plan.md"), {sha_a})
            self.assertEqual(pbh.held_in("ref", "empty.md"), set())
            self.assertEqual(pbh.held_in("ref", "missing.py"), set())

    def test_blob_caches_hits_and_misses_and_splits_colons(self) -> None:
        calls: list[tuple[str, str | None, str]] = []

        def fake_read(root: str, ref: str | None, path: str) -> bytes | None:
            calls.append((root, ref, path))
            return b"payload" if path == "dir/a:b.txt" else None

        with unittest.mock.patch.dict(pbh.tool, {"read": fake_read}):
            self.assertEqual(pbh.blob("HEAD:dir/a:b.txt"), b"payload")
            self.assertEqual(pbh.blob("HEAD:dir/a:b.txt"), b"payload")
            self.assertIsNone(pbh.blob("HEAD:missing.txt"))
            self.assertIsNone(pbh.blob("HEAD:missing.txt"))

        self.assertEqual(
            calls,
            [(".", "HEAD", "dir/a:b.txt"), (".", "HEAD", "missing.txt")],
        )

    def test_git_decodes_with_replacement(self) -> None:
        with unittest.mock.patch.dict(pbh.tool, {"git": lambda root, *args: b"line\xff\n"}):
            self.assertEqual(pbh.git("status"), "line\ufffd\n")


class TestSyntheticHistoryRepo(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_cwd = os.getcwd()
        isolated = _isolated_git_env()
        env_patch = unittest.mock.patch.dict(os.environ, isolated, clear=True)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        tool_env_patch = unittest.mock.patch.dict(pbh.tool["ENV"], _tool_env(isolated), clear=True)
        tool_env_patch.start()
        self.addCleanup(tool_env_patch.stop)
        pbh.SEEN.clear()
        self.addCleanup(pbh.SEEN.clear)
        tmp = tempfile.TemporaryDirectory(prefix="pinned_history_test_")
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, self._orig_cwd)
        self.repo = Path(tmp.name).resolve()

    def _run_main(self) -> tuple[list[str], list[list[str]], str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            pbh.main()
        raw_out = out_buf.getvalue()
        self.assertNotIn("\r\n", raw_out)
        rows = list(csv.reader(io.StringIO(raw_out, newline="")))
        return rows[0], rows[1:], err_buf.getvalue()

    def test_moves_tracks_changes_and_deletions_ignores_additions_and_noops(self) -> None:
        v1 = b"id\n1\n"
        v2 = b"id\n1\n2\n"
        v3 = b"id\n1\n2\n3\n"
        a1 = b"added\n1\n"

        _init_repo(self.repo, {"tools/shared.csv": v1, "tools/static.csv": b"s1\n"})
        # Addition of a shared file (old is None -> skipped by moves()).
        _make_merge_commit(
            self.repo,
            "add-file",
            {"tools/added_later.csv": a1},
            "Add second shared file",
            date="2027-01-02T10:10:00Z",
        )
        # Unrelated merge commit (shared files unchanged -> skipped).
        _make_merge_commit(
            self.repo,
            "noop",
            {"notes.txt": "unrelated\n"},
            "Unrelated merge",
            date="2027-01-02T10:20:00Z",
        )
        # Modification of tools/shared.csv (v1 -> v2 -> yielded).
        m_change = _make_merge_commit(
            self.repo,
            "change-shared",
            {"tools/shared.csv": v2},
            "Update shared.csv",
            date="2027-01-02T10:30:00Z",
        )
        # Deletion of tools/added_later.csv (old=a1, new=None -> yielded).
        m_delete = _make_merge_commit(
            self.repo,
            "delete-added",
            {"tools/added_later.csv": None},
            "Delete added_later.csv",
            date="2027-01-02T10:40:00Z",
        )
        # Modification after REPAIRS[5581] (must not be returned by moves()).
        _make_merge_commit(
            self.repo,
            "after-cutoff",
            {"tools/shared.csv": v3},
            "After cutoff",
            date="2027-01-02T10:50:00Z",
        )

        os.chdir(self.repo)
        shared = ("tools/shared.csv", "tools/static.csv", "tools/added_later.csv", "tools/never_existed.csv")
        with unittest.mock.patch.object(pbh, "SHARED", shared), unittest.mock.patch.object(
            pbh, "REPAIRS", {5581: m_delete}
        ):
            found = list(pbh.moves())

        self.assertEqual(
            found,
            [
                (m_change, "tools/shared.csv", pbh.digests(v1)),
                (m_delete, "tools/added_later.csv", pbh.digests(a1)),
            ],
        )

    def test_main_classifies_all_states_pages_blobs_later_and_unrepaired(self) -> None:
        a_v1, a_v2 = b"a\n1\n", b"a\n1\n2\n"
        b_v1, b_v2 = b"b\n1\n", b"b\n1\n2\n"
        sha_a1, blob_a1 = _sha256(a_v1), _blob_id(a_v1)
        sha_a2 = _sha256(a_v2)
        sha_b1, sha_b2 = _sha256(b_v1), _sha256(b_v2)

        _init_repo(
            self.repo,
            {
                "tools/shared_a.csv": a_v1,
                "tools/shared_b.csv": b_v1,
                "tools/static.csv": b"static\n",
                "tools/as_published.py": f'PUBLISHED = {{"{sha_a1}": ("tools/shared_a.csv", "{blob_a1}")}}\n',
                "tools/run_checks.py": "CHECKS = ()\n",
                "experiments/s_direct/run.py": f"PIN = '{sha_a1}'\n",
                "experiments/s_list/check.py": "LIST = 'inputs.sha256'\n",
                "experiments/s_list/inputs.sha256": f"{sha_a1}  ../../tools/shared_a.csv\n",
                "experiments/s_tsv/check.py": "MANIFEST = 'pins.tsv'\n",
                "experiments/s_tsv/pins.tsv": f"shared_a\t{sha_a1}\n",
                "experiments/s_page/analyze.py": "PLAN = 'plan.md'\n",
                "experiments/s_page/plan.md": f"# Plan\n\n{sha_a1}  tools/shared_a.csv\n",
                "experiments/s_blob/fetch.py": f"BLOB = '{blob_a1}'\n",
                "experiments/s_unrepaired/watch.py": f"PIN = '{sha_a1}'\n",
                "experiments/s_nomatch/clean.py": "VALUE = 1\n",
                "experiments/s_test/test_helper.py": "assert True\n",
            },
            date="2027-01-02T10:00:00Z",
        )

        # Breaking merge 1: moves shared_a while direct, list, page, blob, unrepaired are already on main.
        _make_merge_commit(
            self.repo,
            "break-a",
            {"tools/shared_a.csv": a_v2},
            "Move shared_a",
            date="2027-01-02T10:10:00Z",
        )

        # Breaking merge 2: moves shared_b and simultaneously introduces extra.py holding B_V1
        # (extra.py is NOT at ^1, so merge_held_at_the_time will be "no" once s_later triggers break-b).
        _make_merge_commit(
            self.repo,
            "break-b",
            {
                "tools/shared_b.csv": b_v2,
                "experiments/s_added_at_break/extra.py": f"PIN = '{sha_b1}'\n",
            },
            "Move shared_b",
            date="2027-01-02T10:20:00Z",
        )

        # Arrives on main AFTER shared_b already moved -> state == "came later".
        _make_merge_commit(
            self.repo,
            "late-pr",
            {"experiments/s_later/late.py": f"PIN = '{sha_b1}'\n"},
            "Add late script pinning old shared_b",
            date="2027-01-02T10:30:00Z",
        )

        # Repair merge: updates repaired scripts, modifies excluded scripts, adds a new .py file.
        m_repair = _make_merge_commit(
            self.repo,
            "repair-all",
            {
                "experiments/s_direct/run.py": f"PIN = '{sha_a2}'\n",
                "experiments/s_list/check.py": "LIST = 'inputs.sha256'  # repaired\n",
                "experiments/s_tsv/check.py": "MANIFEST = 'pins.tsv'  # repaired\n",
                "experiments/s_page/analyze.py": "PLAN = 'plan.md'  # repaired\n",
                "experiments/s_blob/fetch.py": f"BLOB = '{_blob_id(a_v2)}'\n",
                "experiments/s_later/late.py": f"PIN = '{sha_b2}'\n",
                "experiments/s_nomatch/clean.py": "VALUE = 2\n",
                "experiments/s_test/test_helper.py": "assert 1 == 1\n",
                "tools/as_published.py": "PUBLISHED = {}\n",
                "tools/run_checks.py": "CHECKS = ('tools/test_helper.py',)\n",
                "experiments/s_added_in_repair/new.py": f"PIN = '{sha_a1}'\n",
            },
            "Repair pinned scripts",
            date="2027-01-02T10:40:00Z",
        )

        os.chdir(self.repo)
        shared = ("tools/shared_a.csv", "tools/shared_b.csv", "tools/static.csv")
        with unittest.mock.patch.object(pbh, "SHARED", shared), unittest.mock.patch.object(
            pbh, "REPAIRS", {5581: m_repair}
        ):
            header, rows, stderr = self._run_main()

        self.assertEqual(header, CSV_HEADER)
        expected_rows = [
            ["5581", "experiments/s_added_at_break/extra.py", "no", "", "yes", "yes", "pin the old version", "no"],
            ["5581", "experiments/s_blob/fetch.py", "yes", "on main", "yes", "yes", "git blob id", "yes"],
            ["5581", "experiments/s_direct/run.py", "yes", "on main", "yes", "yes", "pin the old version", "yes"],
            ["5581", "experiments/s_later/late.py", "yes", "came later", "no", "no", "", ""],
            ["5581", "experiments/s_list/check.py", "yes", "on main", "yes", "yes", "pin the old version", "yes"],
            ["5581", "experiments/s_nomatch/clean.py", "yes", "no digest of the file", "no", "no", "", ""],
            ["5581", "experiments/s_page/analyze.py", "yes", "on main", "no", "yes", "pin the old version", "yes"],
            ["5581", "experiments/s_tsv/check.py", "yes", "on main", "yes", "yes", "pin the old version", "yes"],
            ["5581", "experiments/s_unrepaired/watch.py", "no", "", "yes", "yes", "pin the old version", "yes"],
        ]
        self.assertEqual(rows, expected_rows)
        self.assertEqual(
            stderr.strip(),
            "5581 7 repaired, 2 breaking merges, 1 with the version held at the time",
        )

    def test_empty_and_missing_history_cases(self) -> None:
        _init_repo(self.repo, {"tools/shared.csv": b"v1\n", "notes.md": "hello\n"})
        m_non_py = _make_merge_commit(
            self.repo,
            "docs-and-tests",
            {
                "notes.md": "updated\n",
                "tools/test_dummy.py": "assert True\n",
            },
            "Non-repaired changes only",
            date="2027-01-02T10:15:00Z",
        )

        os.chdir(self.repo)
        # 1. Empty REPAIRS and SHARED -> header only, no stderr.
        with unittest.mock.patch.object(pbh, "SHARED", ()), unittest.mock.patch.object(pbh, "REPAIRS", {}):
            header, rows, stderr = self._run_main()
        self.assertEqual(header, CSV_HEADER)
        self.assertEqual(rows, [])
        self.assertEqual(stderr, "")

        # 2. Repair with zero repaired programs and zero moves -> header only + 0/0/0 stderr summary.
        with unittest.mock.patch.object(pbh, "SHARED", ("tools/shared.csv",)), unittest.mock.patch.object(
            pbh, "REPAIRS", {5581: m_non_py}
        ):
            header2, rows2, stderr2 = self._run_main()
        self.assertEqual(header2, CSV_HEADER)
        self.assertEqual(rows2, [])
        self.assertEqual(stderr2.strip(), "5581 0 repaired, 0 breaking merges, 0 with the version held at the time")

        # 3. Missing history commit (unmocked REPAIRS[5581] absent from repo) exits cleanly via SystemExit.
        with self.assertRaises(SystemExit) as ctx:
            list(pbh.moves())
        self.assertIn(pbh.REPAIRS[5581], str(ctx.exception))

        res = subprocess.run(
            [sys.executable, "-I", str(TOOLS_DIR / "pinned_by_history.py")],
            cwd=self.repo,
            env=_isolated_git_env(),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn(pbh.REPAIRS[5581], res.stderr)


class TestGitIsolation(unittest.TestCase):
    @staticmethod
    def _snapshot_repo(repo: Path) -> dict[str, object]:
        index_bytes = (repo / ".git" / "index").read_bytes()
        head_text = (repo / ".git" / "HEAD").read_text(encoding="utf-8")
        config_local = _run_git(repo, "config", "--local", "--list").stdout
        index_stage = _run_git(repo, "ls-files", "--stage").stdout
        status = _run_git(repo, "--no-optional-locks", "status", "--porcelain=v1").stdout
        refs = _run_git(repo, "show-ref").stdout
        working_files = {
            p.relative_to(repo).as_posix(): p.read_bytes()
            for p in sorted(repo.rglob("*"))
            if p.is_file() and ".git" not in p.parts
        }
        return {
            "config_local": config_local,
            "index_bytes": index_bytes,
            "index_stage": index_stage,
            "status": status,
            "refs": refs,
            "head": head_text,
            "working_files": working_files,
        }

    def test_inherited_git_env_and_hooks_leave_second_repo_unchanged(self) -> None:
        v1, v2 = b"shared\n1\n", b"shared\n1\n2\n"
        sha1 = _sha256(v1)
        orig_cwd = os.getcwd()
        self.addCleanup(os.chdir, orig_cwd)
        self.addCleanup(pbh.SEEN.clear)

        with tempfile.TemporaryDirectory(prefix="pinned_hist_other_") as tmp_other, tempfile.TemporaryDirectory(
            prefix="pinned_hist_target_"
        ) as tmp_target, tempfile.TemporaryDirectory(prefix="pinned_hist_poison_") as tmp_poison:
            other_repo = Path(tmp_other).resolve()
            target_repo = Path(tmp_target).resolve()
            poison_dir = Path(tmp_poison).resolve()

            # Second disposable repository that must stay byte-for-byte untouched.
            _init_repo(other_repo, {"sentinel.txt": "untouched\n", "tools/shared.csv": "other\n"})
            _run_git(other_repo, "config", "user.name", "Sentinel Owner")
            _run_git(other_repo, "config", "custom.sentinel", "keep-me")
            before = self._snapshot_repo(other_repo)

            # Poison global config and pre-commit hook that would fail and create a marker if invoked.
            poison_hooks = poison_dir / "hooks"
            poison_hooks.mkdir()
            hook_marker = poison_dir / "hook_ran"
            pre_commit = poison_hooks / "pre-commit"
            pre_commit.write_text(
                f"#!/bin/sh\necho ran > '{hook_marker}'\nexit 1\n",
                encoding="utf-8",
            )
            pre_commit.chmod(0o755)
            poison_gitconfig = poison_dir / "gitconfig"
            poison_gitconfig.write_text(
                f"[user]\n\tname = Poison Global\n[core]\n\thooksPath = {poison_hooks}\n",
                encoding="utf-8",
            )

            polluted_env = {
                "GIT_DIR": str(other_repo / ".git"),
                "GIT_WORK_TREE": str(other_repo),
                "GIT_INDEX_FILE": str(other_repo / ".git" / "index"),
                "GIT_COMMON_DIR": str(other_repo / ".git"),
                "GIT_OBJECT_DIRECTORY": str(other_repo / ".git" / "objects"),
                "GIT_CONFIG_GLOBAL": str(poison_gitconfig),
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.hooksPath",
                "GIT_CONFIG_VALUE_0": str(poison_hooks),
            }

            with unittest.mock.patch.dict(os.environ, polluted_env):
                # 1. Fixture helpers operate only on target_repo.
                _init_repo(
                    target_repo,
                    {
                        "tools/shared.csv": v1,
                        "experiments/study/run.py": f"PIN = '{sha1}'\n",
                    },
                )
                toplevel = _run_git(target_repo, "rev-parse", "--show-toplevel").stdout.strip()
                self.assertEqual(toplevel, str(target_repo))
                _make_merge_commit(
                    target_repo,
                    "break",
                    {"tools/shared.csv": v2},
                    "Break shared",
                    date="2027-01-02T10:15:00Z",
                )
                m_repair = _make_merge_commit(
                    target_repo,
                    "repair",
                    {"experiments/study/run.py": f"PIN = '{_sha256(v2)}'\n"},
                    "Repair run.py",
                    date="2027-01-02T10:30:00Z",
                )

                # 2. Subprocess test startup (setUpModule) under polluted inherited GIT_* env.
                res_sub = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        str(Path(__file__).resolve()),
                        "TestSyntheticHistoryRepo.test_moves_tracks_changes_and_deletions_ignores_additions_and_noops",
                    ],
                    cwd=TOOLS_DIR.parent,
                    env=os.environ.copy(),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res_sub.returncode, 0, res_sub.stdout + res_sub.stderr)

                # 3. Direct in-process calls with isolated env target target_repo and never read other_repo.
                isolated = _isolated_git_env(os.environ)
                with unittest.mock.patch.dict(os.environ, isolated, clear=True), unittest.mock.patch.dict(
                    pbh.tool["ENV"], _tool_env(isolated), clear=True
                ), unittest.mock.patch.object(pbh, "SHARED", ("tools/shared.csv",)), unittest.mock.patch.object(
                    pbh, "REPAIRS", {5581: m_repair}
                ):
                    pbh.SEEN.clear()
                    os.chdir(target_repo)
                    self.assertIsNone(pbh.blob("HEAD:sentinel.txt"))
                    self.assertEqual(pbh.held_in("HEAD^1", "experiments/study/run.py"), {sha1})
                    out_buf = io.StringIO()
                    err_buf = io.StringIO()
                    with redirect_stdout(out_buf), redirect_stderr(err_buf):
                        pbh.main()
                    rows = list(csv.reader(io.StringIO(out_buf.getvalue(), newline="")))
                    self.assertEqual(
                        rows,
                        [
                            CSV_HEADER,
                            ["5581", "experiments/study/run.py", "yes", "on main", "yes", "yes", "pin the old version", "yes"],
                        ],
                    )

            after = self._snapshot_repo(other_repo)
            self.assertEqual(after, before)
            self.assertFalse(hook_marker.exists(), "Poison pre-commit hook should never run")


if __name__ == "__main__":
    unittest.main()
