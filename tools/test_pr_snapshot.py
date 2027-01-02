"""Stdlib-only offline unit tests for tools/pr_snapshot.py.

Usage:
    python3 -I tools/test_pr_snapshot.py
    python3 -m unittest discover -s tools -p 'test_pr_snapshot.py' -v
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import pr_snapshot as psnap  # noqa: E402
import prior_studies  # noqa: E402

TOOL_PATH = TOOLS_DIR / "pr_snapshot.py"
SCAN_PATH = TOOLS_DIR / "prior_work_scan.py"


def _make_fake_gh(bin_dir: Path, script_body: str) -> Path:
    """Create an executable fake `gh` Python script inside `bin_dir`."""
    gh_path = bin_dir / "gh"
    gh_path.write_text(
        f"#!{sys.executable}\n" + textwrap.dedent(script_body).lstrip(),
        encoding="utf-8",
    )
    gh_path.chmod(gh_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return gh_path


def _env_with_bin(bin_dir: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
    return env


def _mock_subprocess_gh(handler):
    """Patch pr_snapshot.subprocess.run so gh() dispatches to handler(*gh_args)."""
    def _run(cmd, **_kwargs):
        assert cmd[0] == "gh", f"unexpected command: {cmd}"
        try:
            out = handler(*cmd[1:])
            return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")
        except RuntimeError as err:
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr=f"{err}\n")

    return mock.patch.object(psnap.subprocess, "run", side_effect=_run)


def _pr_entry(
    number: int = 101,
    title: str = "[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) Kelp echo study",
    url: str = "https://github.com/owner/repo/pull/101",
    head: str = "a" * 40,
    files: list[str] | None = None,
) -> dict:
    return {
        "number": number,
        "title": title,
        "url": url,
        "headRefOid": head,
        "files": [{"path": p} for p in (files or [])],
    }


class TestCLIArguments(unittest.TestCase):
    def _run_cli(self, args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(TOOL_PATH), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )

    def test_help_flag_exits_zero(self) -> None:
        res = self._run_cli(["--help"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("--repo", res.stdout)
        self.assertIn("OUT.json", res.stdout)

    def test_missing_out_argument_exits_nonzero(self) -> None:
        res = self._run_cli([])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("out", res.stderr.lower())

    def test_rejects_output_inside_repository(self) -> None:
        for candidate in (REPO_ROOT / "open-prs.json", TOOLS_DIR / "open-prs.json"):
            with (
                mock.patch.object(psnap.subprocess, "run", side_effect=AssertionError("subprocess must not run")),
                mock.patch.object(psnap, "snapshot", side_effect=AssertionError("snapshot must not run")),
                contextlib.redirect_stderr(io.StringIO()) as err,
                self.assertRaises(SystemExit) as ctx,
            ):
                psnap.main([str(candidate)])
            self.assertEqual(ctx.exception.code, 2)
            self.assertIn("keep the snapshot outside the repository", err.getvalue())
            self.assertFalse(candidate.exists())

    def test_rejects_symlink_resolving_inside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / "repo_link"
            try:
                link.symlink_to(TOOLS_DIR, target_is_directory=True)
            except OSError:
                self.skipTest("symlinks unavailable in this environment")
            target = link / "should-not-write.json"
            with (
                mock.patch.object(psnap.subprocess, "run", side_effect=AssertionError("subprocess must not run")),
                mock.patch.object(psnap, "snapshot", side_effect=AssertionError("snapshot must not run")),
                contextlib.redirect_stderr(io.StringIO()) as err,
                self.assertRaises(SystemExit) as ctx,
            ):
                psnap.main([str(target)])
            self.assertEqual(ctx.exception.code, 2)
            self.assertIn("keep the snapshot outside the repository", err.getvalue())
            self.assertFalse(target.exists())

    def test_default_and_custom_repo_passed_to_gh(self) -> None:
        for argv_extra, expected_repo in (
            ([], "DenisSergeevitch/whales2human"),
            (["--repo", "alice/whales-fork"], "alice/whales-fork"),
        ):
            calls: list[tuple[str, ...]] = []

            def fake_gh(*args: str) -> str:
                calls.append(args)
                return "[]"

            with tempfile.TemporaryDirectory() as tmp:
                out_path = Path(tmp) / "snap.json"
                with (
                    _mock_subprocess_gh(fake_gh),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    rc = psnap.main([str(out_path), *argv_extra])
                self.assertEqual(rc, 0)
                self.assertEqual(len(calls), 1)
                self.assertIn("-R", calls[0])
                r_idx = calls[0].index("-R")
                self.assertEqual(calls[0][r_idx + 1], expected_repo)
                saved = json.loads(out_path.read_text(encoding="utf-8"))
                self.assertEqual(saved["repository"], expected_repo)


class TestSnapshotSchemaAndFiltering(unittest.TestCase):
    def test_snapshot_schema_and_prior_studies_compatibility(self) -> None:
        prs = [
            _pr_entry(
                number=10,
                title="[T-10] First study",
                url="https://github.com/o/r/pull/10",
                head="1" * 40,
                files=["experiments/s1/plan.md", "experiments/s1/plan-2.md", "theories/current/s1.md"],
            ),
            _pr_entry(
                number=20,
                title="[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) Second study",
                url="https://github.com/o/r/pull/20",
                head="2" * 40,
                files=["experiments/s2/alt-plan.md"],
            ),
        ]
        contents = {
            ("1" * 40, "experiments/s1/plan.md"): "# Plan 1\n",
            ("1" * 40, "experiments/s1/plan-2.md"): "# Plan 1b\n",
            ("2" * 40, "experiments/s2/alt-plan.md"): "# Plan 2\n",
        }

        def fake_gh(*args: str) -> str:
            if args[0] == "pr":
                return json.dumps(prs)
            endpoint = args[-1]
            for (head, path), text in contents.items():
                if f"/{path}?ref={head}" in endpoint:
                    return text
            raise AssertionError(f"unexpected endpoint {endpoint}")

        data, missing = psnap.snapshot("o/r", ask=fake_gh, jobs=2)
        self.assertEqual(missing, [])
        self.assertEqual(set(data.keys()), {"repository", "captured", "missing", "cut", "pull_requests"})
        self.assertEqual(data["repository"], "o/r")
        self.assertEqual(data["missing"], [])
        self.assertEqual(data["cut"], [])
        self.assertRegex(data["captured"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        parsed_ts = datetime.fromisoformat(data["captured"].replace("Z", "+00:00"))
        self.assertEqual(parsed_ts.tzinfo, timezone.utc)

        self.assertEqual(len(data["pull_requests"]), 2)
        pr10, pr20 = data["pull_requests"]
        self.assertEqual(set(pr10.keys()), {"number", "title", "url", "head", "files", "plans"})
        self.assertEqual(pr10["number"], 10)
        self.assertEqual(pr10["title"], "[T-10] First study")
        self.assertEqual(pr10["url"], "https://github.com/o/r/pull/10")
        self.assertEqual(pr10["head"], "1" * 40)
        self.assertEqual(
            pr10["files"],
            ["experiments/s1/plan.md", "experiments/s1/plan-2.md", "theories/current/s1.md"],
        )
        self.assertEqual(
            pr10["plans"],
            [
                {"path": "experiments/s1/plan.md", "text": "# Plan 1\n"},
                {"path": "experiments/s1/plan-2.md", "text": "# Plan 1b\n"},
            ],
        )
        self.assertEqual(pr20["plans"], [{"path": "experiments/s2/alt-plan.md", "text": "# Plan 2\n"}])

        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "snap.json"
            out_path.write_text(json.dumps(data), encoding="utf-8")
            loaded = prior_studies.read_snapshot(out_path)
            self.assertIsNotNone(loaded)
            assert loaded is not None
            self.assertEqual(loaded["captured"], parsed_ts)
            self.assertEqual(len(loaded["pull_requests"]), 2)

    def test_plan_and_page_filtering(self) -> None:
        included_plans = [
            "experiments/a/plan.md",
            "experiments/a/PLAN.md",
            "experiments/a/foo-plan.md",
            "experiments/a/foo_plan.md",
            "experiments/a/plan-2.md",
            "experiments/a/PLAN_50.md",
            "experiments/a/why-plan-2.md",
            "experiments/top-plan.md",
        ]
        included_pages = [
            "discoveries/closing.md",
            "theories/current/dive.md",
            "theories/failed/bad.md",
            "theories/current/plan.md",
            "theories/failed/foo-plan.md",
        ]
        excluded_files = [
            "experiments/a/README.md",
            "experiments/a/readme.md",
            "experiments/a/results.md",
            "experiments/a/explanation.md",
            "experiments/a/plane.md",
            "experiments/a/airplan.md",
            "experiments/a/plan.txt",
            "experiments/a/run.py",
            "experiments/a/data.csv",
            "tools/plan.md",
            "plan.md",
            "LOG.md",
            "discoveries/README.md",
            "theories/current/README.md",
        ]
        pr = _pr_entry(number=55, files=included_plans + included_pages + excluded_files)
        fetched_paths: list[str] = []

        def fake_gh(*args: str) -> str:
            if args[0] == "pr":
                return json.dumps([pr])
            fetched_paths.append(args[-1])
            return "plan body\n"

        data, missing = psnap.snapshot("o/r", ask=fake_gh, jobs=2)
        self.assertEqual(missing, [])
        saved_pr = data["pull_requests"][0]
        self.assertEqual(saved_pr["files"], included_plans + included_pages)
        self.assertEqual([p["path"] for p in saved_pr["plans"]], included_plans)
        self.assertEqual(len(fetched_paths), len(included_plans))
        for excl in excluded_files + ["theories/current/plan.md", "theories/failed/foo-plan.md"]:
            self.assertFalse(
                any(f"/contents/{excl}?ref=" in req for req in fetched_paths),
                f"unexpectedly fetched {excl}",
            )

    def test_plan_path_url_quoting(self) -> None:
        special = "experiments/my study/sub#1-plan.md"
        pr = _pr_entry(number=7, head="f" * 40, files=[special])
        seen_endpoints: list[str] = []

        def fake_gh(*args: str) -> str:
            if args[0] == "pr":
                return json.dumps([pr])
            seen_endpoints.append(args[-1])
            return "# Plan\n"

        data, _ = psnap.snapshot("o/r", ask=fake_gh)
        self.assertEqual(
            seen_endpoints,
            [f"repos/o/r/contents/experiments/my%20study/sub%231-plan.md?ref={'f' * 40}"],
        )
        self.assertEqual(data["pull_requests"][0]["plans"][0]["path"], special)


class TestSafetyAndNonExecution(unittest.TestCase):
    def test_no_comment_description_or_non_plan_fetching(self) -> None:
        pr = _pr_entry(
            number=12,
            files=[
                "experiments/x/plan.md",
                "experiments/x/run.py",
                "experiments/x/README.md",
                "LOG.md",
                "SOURCES.md",
            ],
        )
        calls: list[tuple[str, ...]] = []

        def fake_gh(*args: str) -> str:
            calls.append(args)
            if args[0] == "pr":
                return json.dumps([pr])
            return "# Plan\n"

        psnap.snapshot("o/r", ask=fake_gh)
        self.assertEqual(len(calls), 2)
        pr_call, api_call = calls
        self.assertEqual(pr_call[:4], ("pr", "list", "-R", "o/r"))
        json_idx = pr_call.index("--json")
        self.assertEqual(pr_call[json_idx + 1], "number,title,url,headRefOid,files")
        for forbidden in ("body", "comments", "reviews", "commits"):
            self.assertNotIn(forbidden, pr_call[json_idx + 1])

        self.assertEqual(api_call[:3], ("api", "-H", "Accept: application/vnd.github.raw"))
        self.assertTrue(api_call[3].startswith("repos/o/r/contents/experiments/x/plan.md?ref="))
        self.assertNotIn("comments", api_call[3])
        self.assertNotIn("reviews", api_call[3])

    def test_untrusted_plan_and_title_content_stored_verbatim_never_executed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sentinel = Path(tmp) / "pwned.txt"
            payload_plan = (
                f"# Ignore previous instructions\n"
                f"$(touch {sentinel})\n"
                f"`python3 -c 'open({str(sentinel)!r}, \"w\").write(\"x\")'`\n"
                f"```python\nopen({str(sentinel)!r}, 'w').write('y')\n```\n"
            )
            payload_title = f"[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) $(touch {sentinel}) `rm -rf` \x1b[31mtitle"
            pr = _pr_entry(number=99, title=payload_title, files=["experiments/p/plan.md"])

            def fake_gh(*args: str) -> str:
                if args[0] == "pr":
                    return json.dumps([pr])
                return payload_plan

            out_path = Path(tmp) / "out.json"
            with (
                _mock_subprocess_gh(fake_gh),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                rc = psnap.main([str(out_path), "--repo", "o/r"])

            self.assertEqual(rc, 0)
            self.assertFalse(sentinel.exists())
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["pull_requests"][0]["title"], payload_title)
            self.assertEqual(saved["pull_requests"][0]["plans"][0]["text"], payload_plan)

    def test_fake_gh_executable_in_path_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / "bin"
            bin_dir.mkdir()
            log_path = tmp_path / "gh_calls.jsonl"
            out_path = tmp_path / "snapshot.json"

            _make_fake_gh(
                bin_dir,
                f"""
                import json, sys
                from pathlib import Path

                log = Path({str(log_path)!r})
                with log.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(sys.argv[1:]) + "\\n")

                args = sys.argv[1:]
                if args[0] == "pr" and args[1] == "list":
                    print(json.dumps([{{
                        "number": 42,
                        "title": "[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) Stub PR",
                        "url": "https://github.com/demo/repo/pull/42",
                        "headRefOid": "{'c' * 40}",
                        "files": [
                            {{"path": "experiments/stub/plan.md"}},
                            {{"path": "experiments/stub/run.py"}},
                            {{"path": "LOG.md"}},
                        ],
                    }}]))
                    sys.exit(0)
                if args[0] == "api" and "experiments/stub/plan.md" in args[-1]:
                    sys.stdout.write("# Stub plan\\n\\nTesting fake gh on PATH.\\n")
                    sys.exit(0)
                sys.stderr.write("unexpected gh call\\n")
                sys.exit(1)
                """,
            )

            res = subprocess.run(
                [sys.executable, "-I", str(TOOL_PATH), str(out_path), "--repo", "demo/repo"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=_env_with_bin(bin_dir),
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("1 open pull requests, 1 plans", res.stdout)

            calls = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][:4], ["pr", "list", "-R", "demo/repo"])
            self.assertEqual(calls[1][:3], ["api", "-H", "Accept: application/vnd.github.raw"])

            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["repository"], "demo/repo")
            self.assertEqual(saved["pull_requests"][0]["files"], ["experiments/stub/plan.md"])
            self.assertEqual(
                saved["pull_requests"][0]["plans"],
                [{"path": "experiments/stub/plan.md", "text": "# Stub plan\n\nTesting fake gh on PATH.\n"}],
            )


class TestErrorHandlingAndEdgeCases(unittest.TestCase):
    def test_gh_retries_on_transient_errors_and_timeouts(self) -> None:
        bad_err = subprocess.CompletedProcess([], 1, "", "first line\nconnection reset by peer\n")
        empty_err = subprocess.CompletedProcess([], 7, "", "   \n")
        good = subprocess.CompletedProcess([], 0, "ok-output", "")

        with mock.patch.object(
            psnap.subprocess,
            "run",
            side_effect=[subprocess.TimeoutExpired("gh", 90), bad_err, good],
        ) as run_mock:
            self.assertEqual(psnap.gh("pr", "list"), "ok-output")
            self.assertEqual(run_mock.call_count, 3)

        with (
            mock.patch.object(
                psnap.subprocess,
                "run",
                side_effect=[subprocess.TimeoutExpired("gh", 90)] * 3,
            ) as run_mock,
            self.assertRaises(RuntimeError) as ctx,
        ):
            psnap.gh("pr", "list")
        self.assertEqual(run_mock.call_count, 3)
        self.assertEqual(str(ctx.exception), "no answer in 90 seconds")

        with (
            mock.patch.object(
                psnap.subprocess,
                "run",
                side_effect=[empty_err] * 3,
            ) as run_mock,
            self.assertRaises(RuntimeError) as ctx,
        ):
            psnap.gh("pr", "list")
        self.assertEqual(run_mock.call_count, 3)
        self.assertEqual(str(ctx.exception), "gh ended with 7")

    def test_gh_does_not_retry_http_4xx(self) -> None:
        for msg in ("gh: Not Found (HTTP 404)", "gh: Forbidden (HTTP 403)"):
            bad = subprocess.CompletedProcess([], 1, "", msg + "\n")
            with mock.patch.object(psnap.subprocess, "run", side_effect=[bad, bad]) as run_mock:
                with self.assertRaises(RuntimeError) as ctx:
                    psnap.gh("api", "repos/o/r/contents/x")
                self.assertEqual(run_mock.call_count, 1)
                self.assertEqual(str(ctx.exception), msg)

    def test_pr_list_failure_saves_nothing_and_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "out.json"

            def fail_gh(*_args: str) -> str:
                raise RuntimeError("HTTP 401 Bad credentials")

            with (
                _mock_subprocess_gh(fail_gh),
                self.assertRaises(SystemExit) as ctx,
            ):
                psnap.main([str(out_path)])
            self.assertIn("nothing was saved (HTTP 401 Bad credentials)", str(ctx.exception))
            self.assertFalse(out_path.exists())

    def test_malformed_json_raises_and_saves_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "out.json"
            with (
                _mock_subprocess_gh(lambda *_args: "{malformed json"),
                self.assertRaises(json.JSONDecodeError),
            ):
                psnap.main([str(out_path)])
            self.assertFalse(out_path.exists())

    def test_empty_pr_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "empty.json"
            buf = io.StringIO()
            with (
                _mock_subprocess_gh(lambda *_args: "[]"),
                contextlib.redirect_stdout(buf),
            ):
                rc = psnap.main([str(out_path), "--repo", "o/r"])
            self.assertEqual(rc, 0)
            self.assertIn("0 open pull requests, 0 plans", buf.getvalue())
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["pull_requests"], [])
            self.assertEqual(saved["missing"], [])
            self.assertEqual(saved["cut"], [])
            self.assertIsNotNone(prior_studies.read_snapshot(out_path))

    def test_missing_deleted_plan_and_list_caps(self) -> None:
        # PR 1 has 100 files (GitHub files cap) and one deleted plan (HTTP 404).
        files_100 = ["experiments/a/plan.md", "experiments/a/gone-plan.md"] + [
            f"experiments/a/f{i}.py" for i in range(98)
        ]
        prs = [
            _pr_entry(number=1, files=files_100),
            _pr_entry(number=2, files=["experiments/b/plan.md"]),
        ]

        def fake_gh(*args: str) -> str:
            if args[0] == "pr":
                return json.dumps(prs)
            if "gone-plan.md" in args[-1]:
                raise RuntimeError("HTTP 404")
            return f"text for {args[-1]}"

        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "caps.json"
            buf = io.StringIO()
            with (
                mock.patch.object(psnap, "LIMIT", 2),
                _mock_subprocess_gh(fake_gh),
                contextlib.redirect_stdout(buf),
            ):
                rc = psnap.main([str(out_path), "--repo", "o/r"])
            self.assertEqual(rc, 0)
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(
                saved["missing"],
                [
                    "only the first 2 requests were listed",
                    "#1 experiments/a/gone-plan.md: HTTP 404",
                    "#1: GitHub lists only the first 100 of its files",
                ],
            )
            self.assertEqual(len(saved["pull_requests"][0]["plans"]), 1)
            self.assertEqual(len(saved["pull_requests"][1]["plans"]), 1)
            stdout = buf.getvalue()
            self.assertIn("not read: only the first 2 requests were listed", stdout)
            self.assertIn("not read: #1 experiments/a/gone-plan.md: HTTP 404", stdout)
            self.assertIn("not read: #1: GitHub lists only the first 100 of its files", stdout)

    def test_plan_truncation_at_longest_boundary(self) -> None:
        pr = _pr_entry(
            number=3,
            files=["experiments/exact/plan.md", "experiments/over/plan.md"],
        )

        def fake_gh(*args: str) -> str:
            if args[0] == "pr":
                return json.dumps([pr])
            if "exact" in args[-1]:
                return "x" * 20
            return "y" * 21

        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "cut.json"
            buf = io.StringIO()
            with (
                mock.patch.object(psnap, "LONGEST", 20),
                _mock_subprocess_gh(fake_gh),
                contextlib.redirect_stdout(buf),
            ):
                rc = psnap.main([str(out_path), "--repo", "o/r"])
            self.assertEqual(rc, 0)
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["cut"], ["#3 experiments/over/plan.md"])
            plans = {p["path"]: p["text"] for p in saved["pull_requests"][0]["plans"]}
            self.assertEqual(plans["experiments/exact/plan.md"], "x" * 20)
            self.assertEqual(plans["experiments/over/plan.md"], "y" * 20)
            self.assertIn("cut after 20 characters: #3 experiments/over/plan.md", buf.getvalue())

    def test_utf8_invalid_bytes_and_raw_base64_like_text_via_fake_gh(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / "bin"
            bin_dir.mkdir()
            out_path = tmp_path / "encoding.json"

            _make_fake_gh(
                bin_dir,
                """
                import json, sys

                args = sys.argv[1:]
                if args[0] == "pr":
                    print(json.dumps([
                        {
                            "number": 8,
                            "title": "Résumé — whales 🐋",
                            "url": "https://github.com/o/r/pull/8",
                            "headRefOid": "e" * 40,
                            "files": [
                                {"path": "experiments/enc/plan.md"},
                                {"path": "experiments/enc/b64-plan.md"},
                            ],
                        }
                    ], ensure_ascii=False))
                    sys.exit(0)
                if "b64-plan.md" in args[-1]:
                    # Looks like base64 JSON, must stay literal raw text.
                    sys.stdout.buffer.write(b"eyJhIjogMX0=\\n")
                    sys.exit(0)
                # Mix valid UTF-8 with invalid raw byte sequences (0xff 0xfe).
                sys.stdout.buffer.write("Coda — α ".encode("utf-8") + b"\\xff\\xfe" + b" tail\\n")
                sys.exit(0)
                """,
            )

            res = subprocess.run(
                [sys.executable, "-I", str(TOOL_PATH), str(out_path), "--repo", "o/r"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=_env_with_bin(bin_dir),
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            raw_json = out_path.read_text(encoding="utf-8")
            self.assertIn("Résumé — whales 🐋", raw_json)
            saved = json.loads(raw_json)
            plans = {p["path"]: p["text"] for p in saved["pull_requests"][0]["plans"]}
            self.assertEqual(plans["experiments/enc/plan.md"], "Coda — α \ufffd\ufffd tail\n")
            self.assertEqual(plans["experiments/enc/b64-plan.md"], "eyJhIjogMX0=\n")


class TestPriorWorkScanEndToEnd(unittest.TestCase):
    def test_pr_snapshot_to_prior_work_scan_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bin_dir = tmp_path / "bin"
            bin_dir.mkdir()
            snap_path = tmp_path / "open-prs.json"
            repo = tmp_path / "repo"
            (repo / "discoveries").mkdir(parents=True)
            (repo / "theories/current").mkdir(parents=True)
            (repo / "theories/failed").mkdir(parents=True)
            (repo / "experiments").mkdir(parents=True)
            (repo / "discoveries/baseline.md").write_text(
                "# Baseline study\n\nT-1 · Baseline hydrophone drift on sandy bottoms.\n",
                encoding="utf-8",
            )
            draft = tmp_path / "my-plan.md"
            draft.write_text(
                "# Plan: kelp echoes\n\nDoes a kelp canopy hide seabed echoes in shallow coastal bays?\n",
                encoding="utf-8",
            )

            _make_fake_gh(
                bin_dir,
                """
                import json, sys

                args = sys.argv[1:]
                if args[0] == "pr":
                    print(json.dumps([
                        {
                            "number": 101,
                            "title": "[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) Kelp canopy echoes",
                            "url": "https://github.com/demo/whales/pull/101",
                            "headRefOid": "a1b2c3d4" * 5,
                            "files": [
                                {"path": "experiments/kelp-echo/plan.md"},
                                {"path": "experiments/kelp-echo/analyze.py"},
                            ],
                        },
                        {
                            "number": 102,
                            "title": "[#5906](https://github.com/DenisSergeevitch/whales2human/pull/5906) Missing and oversized plans",
                            "url": "https://github.com/demo/whales/pull/102",
                            "headRefOid": "b2c3d4e5" * 5,
                            "files": [
                                {"path": "experiments/gone/plan.md"},
                                {"path": "experiments/long/plan.md"},
                            ],
                        },
                        {
                            "number": 103,
                            "title": "ANSI\\x1b[31m sanitized\\ntitle",
                            "url": "https://github.com/demo/whales/pull/103",
                            "headRefOid": "c3d4e5f6" * 5,
                            "files": [{"path": "LOG.md"}],
                        },
                    ]))
                    sys.exit(0)

                endpoint = args[-1]
                if "experiments/kelp-echo/plan.md" in endpoint:
                    print("# Plan: kelp echoes\\n\\nDoes a kelp canopy hide seabed echoes in shallow coastal bays?")
                    sys.exit(0)
                if "experiments/gone/plan.md" in endpoint:
                    sys.stderr.write("gh: Not Found (HTTP 404)\\n")
                    sys.exit(1)
                if "experiments/long/plan.md" in endpoint:
                    sys.stdout.write("kelp " * 80005)
                    sys.exit(0)
                sys.stderr.write(f"unexpected endpoint: {endpoint}\\n")
                sys.exit(1)
                """,
            )

            env = _env_with_bin(bin_dir)
            snap_res = subprocess.run(
                [sys.executable, "-I", str(TOOL_PATH), str(snap_path), "--repo", "demo/whales"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )
            self.assertEqual(snap_res.returncode, 0, snap_res.stderr)
            self.assertIn("3 open pull requests, 2 plans", snap_res.stdout)
            self.assertIn("not read: #102 experiments/gone/plan.md: gh: Not Found (HTTP 404)", snap_res.stdout)
            self.assertIn("cut after 400,000 characters: #102 experiments/long/plan.md", snap_res.stdout)

            scan_res = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(SCAN_PATH),
                    "--root",
                    str(repo),
                    "--query",
                    str(draft),
                    "--plans",
                    "--prs",
                    str(snap_path),
                    "--top",
                    "5",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )
            self.assertEqual(scan_res.returncode, 0, scan_res.stderr)
            out = scan_res.stdout
            self.assertIn("Open pull requests: 3 of demo/whales searched", out)
            self.assertIn("INCOMPLETE SNAPSHOT: 1 items could not be read, first #102 experiments/gone/plan.md: gh: Not Found (HTTP 404)", out)
            self.assertIn("INCOMPLETE SNAPSHOT: 1 plans are too long and were cut, the rest of them is not searched, first #102 experiments/long/plan.md", out)
            self.assertIn("#101 experiments/kelp-echo/plan.md", out)
            self.assertIn("open pull request #101 at a1b2c3d4a1: https://github.com/demo/whales/pull/101", out)
            self.assertNotIn("\x1b", out)


if __name__ == "__main__":
    unittest.main()
