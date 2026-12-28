"""Offline test suite for tools/ledger_pilot.py (#434).

Verifies:
1. Two unrelated PR branches from the same base adding per-PR fragments across
   all five shared files (reviews, log, sources, failed, experiments) merge
   with ZERO conflicts in both orders (A->B and B->A) and compile identically.
2. Fragment validation rejects malformed dates, missing PR refs, missing @owner,
   non-heading experiments fragments, and wrong column counts (8 log, 4 sources, 3 failed).
3. Read-only preflight ignores unrelated files added on `main` during reconciliation
   and catches real drift if a branch's own analysis file is altered.
4. `build` works cleanly against a temporary copy of all five real repository files
   (DISCOVERY_REVIEWS.md, LOG.md, SOURCES.md, theories/failed/README.md, experiments/README.md).
5. `audit --pr <N>` passes on a valid PR (including real merged PR #1290) and
   catches broken local links, wrong column counts, and misplaced SOURCES.md rows.
6. `resolve` combines both sides' added lines in conflicted shared ledgers and stages them.
   With --edits, for merges of main into a PR branch only, it also takes over a row or paragraph
   that one side changed, in any Markdown file. It refuses everything else without touching a file.

Usage:
    python3 -I tools/test_ledger_pilot.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import itertools
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("ledger_pilot.py")
REPO_ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def init_repo(repo: Path) -> None:
    run(["git", "init", "-b", "main"], cwd=repo)
    run(["git", "config", "user.email", "test@example.com"], cwd=repo)
    run(["git", "config", "user.name", "Test"], cwd=repo)
    (repo / "DISCOVERY_REVIEWS.md").write_text(
        "# Discovery reviews\n\n2026-12-20 · #1 · Historical entry.\n",
        encoding="utf-8",
    )
    (repo / "LOG.md").write_text(
        "# Log\n\n## Contributions\n\n"
        "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
        "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n",
        encoding="utf-8",
    )
    (repo / "SOURCES.md").write_text(
        "# Sources\n\n## Use log\n\n"
        "| Date | Owner and PR | Work | Sources and use |\n"
        "| --- | --- | --- | --- |\n"
        "| 2026-12-20 | @init · #1 | W01 | Seed S01 |\n\n"
        "For a new entry use the date, owner, linked PR number, experiment ID, linked source IDs and exact use.\n\n"
        "## Which recordings overlap\n\nDetails here.\n",
        encoding="utf-8",
    )
    (repo / "theories" / "failed").mkdir(parents=True)
    (repo / "theories" / "failed" / "README.md").write_text(
        "# Failed theories\n\n"
        "| Claim we set aside | What defeated it | What to preserve |\n"
        "| --- | --- | --- |\n"
        "| [T-1 · Seed](seed.md) | Failed. | Keep seed. |\n\n"
        "[Live questions](../current/) · [Experiment log](../../LOG.md) · [Source credits](../../SOURCES.md)\n",
        encoding="utf-8",
    )
    (repo / "experiments").mkdir(parents=True)
    (repo / "experiments" / "README.md").write_text(
        "# Reproduce the findings\n\n## Seed\n\nRun seed.\n",
        encoding="utf-8",
    )
    (repo / "analysis.py").write_text("print('base')\n", encoding="utf-8")
    run(["git", "add", "."], cwd=repo)
    run(["git", "commit", "-m", "Base commit"], cwd=repo)


def add_pr_fragments(repo: Path, pr_num: int, owner: str) -> None:
    for kind in ("reviews", "log", "sources", "failed", "experiments"):
        (repo / "records" / kind).mkdir(parents=True, exist_ok=True)
    (repo / "records" / "reviews" / f"{pr_num}.md").write_text(
        f"2026-12-22 · [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) · No discovery changed. Added test {pr_num}.\n",
        encoding="utf-8",
    )
    (repo / "records" / "log" / f"{pr_num}.md").write_text(
        f"| 2026-12-22 | T-{pr_num} | {owner} | [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) | Q{pr_num} | R{pr_num} | V{pr_num} | S01 |\n",
        encoding="utf-8",
    )
    (repo / "records" / "sources" / f"{pr_num}.md").write_text(
        f"| 2026-12-22 | {owner} · [#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}) | T-{pr_num} | Reused S01 |\n",
        encoding="utf-8",
    )
    (repo / "records" / "failed" / f"{pr_num}.md").write_text(
        f"| [T-{pr_num} · Claim {pr_num}](t{pr_num}.md) | Failed test {pr_num}. | Preserve control {pr_num}. |\n",
        encoding="utf-8",
    )
    (repo / "records" / "experiments" / f"{pr_num}.md").write_text(
        f"## T-{pr_num} · Replay {pr_num}\n\n[#{pr_num}](https://github.com/DenisSergeevitch/whales2human/pull/{pr_num}). Run `python3 -I exp_{pr_num}.py`.\n",
        encoding="utf-8",
    )


def test_two_branch_zero_conflict() -> None:
    compiled_outputs: list[tuple[str, ...]] = []
    for order in (("pr-2001", "pr-2002"), ("pr-2002", "pr-2001")):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_repo(repo)

            run(["git", "checkout", "-b", "pr-2001", "main"], cwd=repo)
            add_pr_fragments(repo, 2001, "@alice")
            (repo / "exp_2001.py").write_text("print(2001)\n", encoding="utf-8")
            run(["git", "add", "."], cwd=repo)
            run(["git", "commit", "-m", "Add PR 2001"], cwd=repo)

            run(["git", "checkout", "-b", "pr-2002", "main"], cwd=repo)
            add_pr_fragments(repo, 2002, "@bob")
            (repo / "exp_2002.py").write_text("print(2002)\n", encoding="utf-8")
            run(["git", "add", "."], cwd=repo)
            run(["git", "commit", "-m", "Add PR 2002"], cwd=repo)

            run(["git", "checkout", "main"], cwd=repo)
            for branch in order:
                pre = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "preflight", "--base", "main", "--head", branch])
                assert pre.returncode == 0, f"Preflight failed for {branch} in order {order}: {pre.stdout} {pre.stderr}"
                m = run(["git", "merge", "--no-ff", branch, "-m", f"Merge {branch}"], cwd=repo)
                assert m.returncode == 0, f"Merge conflicted for {branch} in order {order}: {m.stdout} {m.stderr}"

            b = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "build"])
            assert b.returncode == 0, f"Build failed: {b.stdout} {b.stderr}"
            chk = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "build", "--check"])
            assert chk.returncode == 0, f"Build --check failed: {chk.stdout} {chk.stderr}"

            rev = (repo / "DISCOVERY_REVIEWS.md").read_text(encoding="utf-8")
            log = (repo / "LOG.md").read_text(encoding="utf-8")
            src = (repo / "SOURCES.md").read_text(encoding="utf-8")
            fail = (repo / "theories" / "failed" / "README.md").read_text(encoding="utf-8")
            exp = (repo / "experiments" / "README.md").read_text(encoding="utf-8")
            for text in (rev, log, src, exp):
                assert text.count("#2001") == 1 and text.count("#2002") == 1
            assert fail.count("T-2001") == 1 and fail.count("T-2002") == 1
            assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
            assert fail.index("<!-- ledger-pilot:failed:end -->") < fail.index("[Live questions](../current/)")
            compiled_outputs.append((rev, log, src, fail, exp))

    assert compiled_outputs[0] == compiled_outputs[1], "Merge order changed compiled ledger output!"
    print("PASS: two-branch zero-conflict merge across all 5 shared files in both orders")


def test_validation_rejects_bad_fragments() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        for kind in ("log", "sources", "failed", "experiments"):
            (repo / "records" / kind).mkdir(parents=True)
        (repo / "records" / "log" / "999.md").write_text(
            "| 2026-12-22 | T-999 | no_at | #888 | Q | R | V | S01 |\n",
            encoding="utf-8",
        )
        (repo / "records" / "sources" / "999.md").write_text(
            "| 2026-12-22 | @alice | #999 | T-999 | S01 | Reused S01 |\n",
            encoding="utf-8",
        )
        (repo / "records" / "failed" / "999.md").write_text(
            "| Only two | columns |\n",
            encoding="utf-8",
        )
        (repo / "records" / "experiments" / "999.md").write_text(
            "Missing heading for #999\n",
            encoding="utf-8",
        )
        res = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "validate"])
        assert res.returncode == 1
        assert "missing PR reference" in res.stderr
        assert "missing @owner" in res.stderr
        assert "expected 4 columns for sources table, got 6" in res.stderr
        assert "expected 3 columns for failed table, got 2" in res.stderr
        assert "must start with a '## ' section heading" in res.stderr
    print("PASS: validation rejects malformed fragments and wrong column counts")


def test_preflight_ignores_unrelated_main_files_and_catches_real_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)

        run(["git", "checkout", "-b", "pr-conflict", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3001 | @a | #3001 | Q | R | V | S01 |\n")
        (repo / "exp_3001.py").write_text("print(3001)\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3001"], cwd=repo)
        prior_sha = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()

        run(["git", "checkout", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3000 | @b | #3000 | Q | R | V | S01 |\n")
        (repo / "unrelated_other_pr.py").write_text("print('other PR on main')\n", encoding="utf-8")
        (repo / "analysis.py").write_text("print('updated on main')\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3000 on main with unrelated files"], cwd=repo)

        pre = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "preflight", "--base", "main", "--head", "pr-conflict"])
        assert pre.returncode == 1 and "LEDGER-ONLY CONFLICT" in pre.stdout

        run(["git", "checkout", "pr-conflict"], cwd=repo)
        run(["git", "merge", "main"], cwd=repo)
        (repo / "LOG.md").write_text(
            "# Log\n\n## Contributions\n\n"
            "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n"
            "| 2026-12-22 | T-3000 | @b | #3000 | Q | R | V | S01 |\n"
            "| 2026-12-22 | T-3001 | @a | #3001 | Q | R | V | S01 |\n",
            encoding="utf-8",
        )
        run(["git", "add", "LOG.md"], cwd=repo)
        run(["git", "commit", "-m", "Reconcile LOG.md"], cwd=repo)

        pre2 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre2.returncode == 0 and "RECONCILIATION VERIFIED" in pre2.stdout

        (repo / "exp_3001.py").write_text("print('altered!')\n", encoding="utf-8")
        run(["git", "add", "exp_3001.py"], cwd=repo)
        run(["git", "commit", "-m", "Alter analysis file"], cwd=repo)
        pre3 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre3.returncode == 1 and "RECONCILIATION DRIFT" in pre3.stdout and "exp_3001.py" in pre3.stdout
    print("PASS: preflight ignores unrelated main changes and catches real branch drift")


def test_build_against_real_repo_ledgers() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy_root = Path(tmp)
        for rel in ("DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md", "theories/failed/README.md", "experiments/README.md"):
            dst = copy_root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, dst)
        add_pr_fragments(copy_root, 9999, "@tester")
        b = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build"])
        assert b.returncode == 0, f"Build on real ledgers failed: {b.stdout} {b.stderr}"
        chk = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build", "--check"])
        assert chk.returncode == 0, f"Build --check failed: {chk.stdout} {chk.stderr}"

        src = (copy_root / "SOURCES.md").read_text(encoding="utf-8")
        assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
        fail = (copy_root / "theories" / "failed" / "README.md").read_text(encoding="utf-8")
        assert fail.index("<!-- ledger-pilot:failed:end -->") < fail.index("[Live questions](../current/)")
        exp = (copy_root / "experiments" / "README.md").read_text(encoding="utf-8")
        assert exp.count("#9999") == 1
    print("PASS: build places compiled blocks in the right sections of all 5 real repo files")


def test_audit_subcommand() -> None:
    # 1. Verify audit passes on real merged PR #1290 and #1292 (even when #1379 cites #1292!)
    for real_pr in ("1290", "1292"):
        real_res = run([sys.executable, "-I", str(TOOL), "--root", str(REPO_ROOT), "audit", "--pr", real_pr])
        assert real_res.returncode == 0, f"Audit failed on real PR #{real_pr}: {real_res.stdout} {real_res.stderr}"
        assert "local link scan skipped" in real_res.stdout and "local links OK" not in real_res.stdout

    # 2. Synthetic test: a later PR #501 citing #500 in all 3 files must NOT break audit --pr 500
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-22 · [#500](https://example.com/pull/500) · No discovery changed.\n")
            f.write("\n2026-12-22 · [#501](https://example.com/pull/501) · No discovery changed. Follow-up to [#500](https://example.com/pull/500).\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-500 | @a | [#500](https://example.com/pull/500) | Q | R | V | S01 |\n")
            f.write("| 2026-12-22 | T-501 | @b | [#501](https://example.com/pull/501) | Follows [#500](https://example.com/pull/500) | R | V | S01 |\n")
        src_txt = (repo / "SOURCES.md").read_text(encoding="utf-8")
        src_txt = src_txt.replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-22 | @a · [#500](https://example.com/pull/500) | T-500 | S01 |\n"
            "| 2026-12-22 | @b · [#501](https://example.com/pull/501) | T-501 | Reuses [#500](https://example.com/pull/500) S01 |\n\n"
            "For a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(src_txt, encoding="utf-8")
        cite_ok = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500"])
        assert cite_ok.returncode == 0, f"Later citation broke audit: {cite_ok.stdout} {cite_ok.stderr}"
        assert "local link scan skipped" in cite_ok.stdout

        # Test additional merged DISCOVERY_REVIEWS wordings: 'by @owner in', 'for', and '([#N])'
        for num, dr_line in [
            (502, "*Reviewed 2026-12-22 by @alice in [#502](https://example.com/pull/502). No discovery changed.*"),
            (503, "Reviewed 2026-12-22 for [#503](https://example.com/pull/503). No discovery changed."),
            (504, "Reviewed 2026-12-22 ([#504](https://example.com/pull/504)). No discovery changed."),
        ]:
            with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
                f.write(f"\n{dr_line}\n")
            with (repo / "LOG.md").open("a", encoding="utf-8") as f:
                f.write(f"| 2026-12-22 | T-{num} | @a | [#{num}](https://example.com/pull/{num}) | Q | R | V | S01 |\n")
            st = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
                "\n\nFor a new entry use the date,",
                f"\n| 2026-12-22 | @a · [#{num}](https://example.com/pull/{num}) | T-{num} | S01 |\n\nFor a new entry use the date,",
            )
            (repo / "SOURCES.md").write_text(st, encoding="utf-8")
            vr = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", str(num)])
            assert vr.returncode == 0, f"Wording variant #{num} failed: {vr.stdout} {vr.stderr}"

    # 2. Verify audit catches broken local links and misplaced SOURCES.md rows in synthetic repo
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        run(["git", "checkout", "-b", "pr-500", "main"], cwd=repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-22 · [#500](https://example.com/pull/500) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-500 | @a | [#500](https://example.com/pull/500) | Q | R | V | S01 |\n")
        # Misplace SOURCES.md row AFTER ## Which recordings overlap
        with (repo / "SOURCES.md").open("a", encoding="utf-8") as f:
            f.write("\n| 2026-12-22 | @a · [#500](https://example.com/pull/500) | T-500 | S01 |\n")
        # Add a Markdown report with a broken local link
        (repo / "theories" / "failed" / "t500.md").write_text("# T-500\nIgnore `[code](ignored.md)` and valid [titled](README.md \"Index\"), but flag [missing](does-not-exist.md) and [ref][badref].\n\n[badref]: missing-ref.md \"Broken Ref\"\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 500 with errors"], cwd=repo)

        bad = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500", "--base", "main"])
        assert bad.returncode == 1
        assert "SOURCES.md: expected 1 Use log row" in bad.stderr
        assert "broken relative link 'does-not-exist.md'" in bad.stderr and "ignored.md" not in bad.stderr
        assert "broken relative link 'missing-ref.md'" in bad.stderr and "README.md" not in bad.stderr
        bad_base = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "500", "--base", "nonexistent-ref"])
        assert bad_base.returncode == 1 and "could not resolve --base ref 'nonexistent-ref'" in bad_base.stderr

        # 3. Verify audit catches blank-line-detached rows (even when preceded by another orphan pipe row)
        run(["git", "checkout", "-b", "pr-501", "main"], cwd=repo)
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#501](https://example.com/pull/501) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write(
                "\n| 2026-12-23 | T-499 | @z | [#499](https://example.com/pull/499) | Q | R | V | S01 |\n"
                "| 2026-12-23 | T-501 | @a | [#501](https://example.com/pull/501) | Q | R | V | S01 |\n"
            )
        st501 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "For a new entry use the date,",
            "\n| 2026-12-23 | @z · [#499](https://example.com/pull/499) | T-499 | S01 |\n"
            "| 2026-12-23 | @a · [#501](https://example.com/pull/501) | T-501 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st501, encoding="utf-8")
        ft501 = (repo / "theories" / "failed" / "README.md").read_text(encoding="utf-8").replace(
            "[Live questions](../current/)",
            "\n| [T-499 · Orphan](t499.md) | R | N |\n"
            "| [T-501 · Detached](t501.md) | R | N |\n\n[Live questions](../current/)",
        )
        (repo / "theories" / "failed" / "README.md").write_text(ft501, encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 501 with detached multi-row table blocks"], cwd=repo)
        det = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "501", "--base", "main"])
        assert det.returncode == 1, det.stdout
        assert "LOG.md: PR #501 row is detached from the table" in det.stderr, det.stderr
        assert "SOURCES.md: PR #501 row is detached from the table" in det.stderr, det.stderr
        assert "theories/failed/README.md: line " in det.stderr and "row is detached from the table" in det.stderr, det.stderr
        det_nobase = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "501"])
        assert det_nobase.returncode == 1, det_nobase.stdout
        assert "LOG.md: PR #501 row is detached from the table" in det_nobase.stderr, det_nobase.stderr
        assert "SOURCES.md: PR #501 row is detached from the table" in det_nobase.stderr, det_nobase.stderr

        # 4. Verify audit catches detached/malformed rows in LOG.md Open tracks (including 5-col shifted PR),
        #    theories/current/README.md, and discoveries/README.md (including diff-changed rows with older IDs)
        run(["git", "checkout", "-b", "pr-502", "main"], cwd=repo)
        (repo / "theories" / "current").mkdir(parents=True, exist_ok=True)
        (repo / "theories" / "current" / "README.md").write_text(
            "# Current\n\n| Track | Status |\n| --- | --- |\n| [T-1](a.md) | ok |\n",
            encoding="utf-8",
        )
        (repo / "discoveries").mkdir(parents=True, exist_ok=True)
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        (repo / "theories" / "current" / "a.md").write_text("# A\n", encoding="utf-8")
        (repo / "discoveries" / "a.md").write_text("# A\n", encoding="utf-8")
        log_orig = (repo / "LOG.md").read_text(encoding="utf-8")
        (repo / "LOG.md").write_text(
            "## Open tracks\n\n| ID | Take this on | Evidence | Owner and PR |\n| --- | --- | --- | --- |\n| T-1 | A | E | @a |\n\n"
            + log_orig,
            encoding="utf-8",
        )
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "Add index tables on base"], cwd=repo)
        base_502 = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()

        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#502](https://example.com/pull/502) · No discovery changed.\n")
        log_502 = (repo / "LOG.md").read_text(encoding="utf-8").replace(
            "| T-1 | A | E | @a |\n\n",
            "| T-1 | A | E | @a |\n| T-99 | Extra | pipe | breaks | @a · [#502](https://example.com/pull/502) |\n\n| T-502 | Detached | E | @a · [#502](https://example.com/pull/502) |\n\n",
        ) + "| 2026-12-23 | T-502 | @a | [#502](https://example.com/pull/502) | Q | R | V | S01 |\n"
        (repo / "LOG.md").write_text(log_502, encoding="utf-8")
        st502 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-23 | @a · [#502](https://example.com/pull/502) | T-502 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st502, encoding="utf-8")
        with (repo / "theories" / "current" / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n| [T-99](a.md) | detached older ID | extra col |\n")
        with (repo / "discoveries" / "README.md").open("a", encoding="utf-8") as f:
            f.write("\n| [W99](a.md) | p | Qualification (T-99) | i |\n")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 502 with detached/malformed index tables"], cwd=repo)
        det502 = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "502", "--base", base_502])
        assert det502.returncode == 1, det502.stdout
        assert "LOG.md: Open tracks row for PR #502 has 5 columns (expected 4)" in det502.stderr, det502.stderr
        assert "LOG.md: Open tracks row for PR #502 is detached from the table" in det502.stderr, det502.stderr
        assert "theories/current/README.md: line " in det502.stderr and "has 3 columns (expected 2)" in det502.stderr, det502.stderr
        assert "discoveries/README.md: line " in det502.stderr and "row is detached from the table" in det502.stderr, det502.stderr

        # 5. Verify inserting a blank line above UNCHANGED existing rows in a modified index is caught
        run(["git", "checkout", "-b", "pr-503", base_502], cwd=repo)
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n| [W02](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        run(["git", "add", "discoveries/README.md"], cwd=repo)
        run(["git", "commit", "-m", "Add second row on base"], cwd=repo)
        base_503 = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write("\n2026-12-23 · [#503](https://example.com/pull/503) · No discovery changed.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-23 | T-503 | @a | [#503](https://example.com/pull/503) | Q | R | V | S01 |\n")
        st503 = (repo / "SOURCES.md").read_text(encoding="utf-8").replace(
            "\n\nFor a new entry use the date,",
            "\n| 2026-12-23 | @a · [#503](https://example.com/pull/503) | T-503 | S01 |\n\nFor a new entry use the date,",
        )
        (repo / "SOURCES.md").write_text(st503, encoding="utf-8")
        # Insert ONLY a blank line above the unchanged W02 row
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| [W01](a.md) | p | s | i |\n\n| [W02](a.md) | p | s | i |\n",
            encoding="utf-8",
        )
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 503 inserts blank line detaching unchanged row"], cwd=repo)
        det503 = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", "503", "--base", base_503])
        assert det503.returncode == 1, det503.stdout
        assert "discoveries/README.md: line 7 row is detached from the table" in det503.stderr, det503.stderr
    print("PASS: audit verifies real PR #1290 and catches misplaced/detached rows and broken links")


def test_check_tables_subcommand() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        (repo / "discoveries").mkdir(parents=True, exist_ok=True)
        (repo / "discoveries" / "README.md").write_text(
            "# Discoveries\n\n| Record | Prediction | Status | Inspect |\n| --- | --- | --- | --- |\n| W01 | p | s | i |\n",
            encoding="utf-8",
        )
        (repo / "theories" / "current").mkdir(parents=True, exist_ok=True)
        (repo / "theories" / "current" / "README.md").write_text(
            "# Current\n\n| Track | Status |\n| --- | --- |\n| T-1 | ok |\n",
            encoding="utf-8",
        )
        log_orig = (repo / "LOG.md").read_text(encoding="utf-8")
        (repo / "LOG.md").write_text(
            "## Open tracks\n\n| ID | Take this on | Evidence | Owner and PR |\n| --- | --- | --- | --- |\n| T-1 | A | E | @a |\n\n## Launch\n\n"
            + log_orig,
            encoding="utf-8",
        )
        ok = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "check-tables"])
        assert ok.returncode == 0 and "TABLES PASS" in ok.stdout, f"{ok.stdout} {ok.stderr}"

        # Break SOURCES.md with missing trailing pipe and break LOG.md Open tracks with a detached row
        src_p = repo / "SOURCES.md"
        src_p.write_text(
            src_p.read_text(encoding="utf-8").replace(
                "\n\nFor a new entry use the date,",
                "\n| 2026-12-25 | @a · [#999](https://example.com/pull/999) | T-999 | Missing trailing pipe\n\nFor a new entry use the date,",
            ),
            encoding="utf-8",
        )
        log_p = repo / "LOG.md"
        log_p.write_text(
            log_p.read_text(encoding="utf-8").replace(
                "## Launch\n",
                "| T-999 | Detached | E | @a |\n\n## Launch\n",
            ),
            encoding="utf-8",
        )
        bad = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "check-tables"])
        assert bad.returncode == 1
        assert "SOURCES.md (Use log):" in bad.stderr and "has 0 columns (expected 4)" in bad.stderr, bad.stderr
        assert "LOG.md (Open tracks):" in bad.stderr and "row is detached from the table" in bad.stderr, bad.stderr

        # Heading-only file with deleted table must fail (not silently pass)
        (repo / "theories" / "current" / "README.md").write_text("# Current\n\nNo table here.\n", encoding="utf-8")
        missing_tbl = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "check-tables", "--only", "theories/current/README.md"])
        assert missing_tbl.returncode == 1 and "no valid 2-column GFM table" in missing_tbl.stderr, missing_tbl.stderr
    print("PASS: check-tables verifies clean shared tables and flags malformed/detached/missing tables")


def ledger_edit(pr_num: int, owner: str):
    link = f"[#{pr_num}](https://example.com/pull/{pr_num})"

    def edit(repo: Path) -> None:
        with (repo / "DISCOVERY_REVIEWS.md").open("a", encoding="utf-8") as f:
            f.write(f"\n2026-12-22 · {link} · No discovery changed. Entry {pr_num}.\n")
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write(f"| 2026-12-22 | T-{pr_num} | {owner} | {link} | Q | R | V | S01 |\n")
        src = repo / "SOURCES.md"
        src.write_text(src.read_text(encoding="utf-8").replace(
            "\n\nFor a new entry", f"\n| 2026-12-22 | {owner} · {link} | T-{pr_num} | S01 |\n\nFor a new entry"
        ), encoding="utf-8")
        with (repo / "experiments" / "README.md").open("a", encoding="utf-8") as f:
            f.write(f"\n## T-{pr_num} · Replay\n\n```sh\npython3 -I exp_{pr_num}.py\n```\n")
    return edit


LOG_TABLE_OF_SAME_WIDTH = "| A | B | C | D | E | F | G | H |\n" + "| --- " * 8 + "|\n" + "| x " * 8 + "|\n"
PAGE = """# Page

One.
Two.

- First
  item.
- Second
  item.

| Whale | Asks | Answer |
| --- | --- | --- |
| **calls** | turn? | Open. |
| | leave? | No sign. |
| **hunts** | follow? | Not shown. |

```sh
python3 -I a.py
python3 -I b.py
```

Last.
"""


def start_merge(repo: Path, branch_edit, main_edit, base_edit=None, into_main=False) -> None:
    """Leave repo with `git merge main` on a branch, or `git merge pr` on main, stopped on conflicts."""
    init_repo(repo)
    (repo / "theories" / "current").mkdir(parents=True, exist_ok=True)
    (repo / "theories" / "current" / "page.md").write_text(PAGE, encoding="utf-8")
    for rel, header, rule in (
        ("discoveries/README.md", "| Record | Prediction | Status | Inspect |", "| --- | --- | --- | --- |"),
        ("theories/current/README.md", "| Track | Status |", "| --- | --- |"),
    ):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(f"# Index\n\n{header}\n{rule}\n", encoding="utf-8")
    replace_in(
        "LOG.md", "## Contributions\n",
        "## Open tracks\n\n| ID | Take this on | Evidence | Owner and PR |\n| --- | --- | --- | --- |\n\n## Contributions\n",
    )(repo)
    run(["git", "add", "."], cwd=repo)
    run(["git", "commit", "-m", "Add the tables check-tables expects"], cwd=repo)
    if base_edit:
        base_edit(repo)
        run(["git", "commit", "-am", "Base edit"], cwd=repo)
    run(["git", "checkout", "-b", "pr"], cwd=repo)
    branch_edit(repo)
    run(["git", "commit", "-am", "Branch"], cwd=repo)
    run(["git", "checkout", "main"], cwd=repo)
    main_edit(repo)
    run(["git", "commit", "-am", "Main"], cwd=repo)
    ours, theirs = ("main", "pr") if into_main else ("pr", "main")
    run(["git", "checkout", ours], cwd=repo)
    assert run(["git", "merge", theirs], cwd=repo).returncode == 1


def resolve(repo: Path, *flags: str) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, "-I", str(TOOL), "--root", str(repo), "resolve", *flags])


def both(*edits):
    return lambda repo: [edit(repo) for edit in edits]


def replace_in(rel: str, old: str, new: str):
    def edit(repo: Path) -> None:
        text = (repo / rel).read_text(encoding="utf-8")
        assert old in text
        (repo / rel).write_text(text.replace(old, new), encoding="utf-8")
    return edit


def test_resolve_combines_added_lines() -> None:
    for into_main in (False, True):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, ledger_edit(602, "@b"), ledger_edit(601, "@a"), into_main=into_main)
            head = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout
            res = resolve(repo, *["--into-main"] * into_main)
            assert res.returncode == 0, res.stderr
            assert "TABLES PASS" in res.stdout
            assert sorted(res.stdout.splitlines())[:-1] == [
                f"RESOLVED: {rel}" for rel in ("DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md", "experiments/README.md")
            ], res.stdout
            assert run(["git", "ls-files", "-u"], cwd=repo).stdout == ""
            assert run(["git", "diff", "--name-only"], cwd=repo).stdout == ""
            assert run(["git", "rev-parse", "HEAD"], cwd=repo).stdout == head
            assert run(["git", "rev-parse", "--verify", "MERGE_HEAD"], cwd=repo).returncode == 0
            for pr_num in ("601", "602"):
                aud = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "audit", "--pr", pr_num])
                assert aud.returncode == 0, aud.stderr
            assert (repo / "experiments" / "README.md").read_text(encoding="utf-8") == (
                "# Reproduce the findings\n\n## Seed\n\nRun seed.\n"
                "\n## T-601 · Replay\n\n```sh\npython3 -I exp_601.py\n```\n"
                "\n## T-602 · Replay\n\n```sh\npython3 -I exp_602.py\n```\n"
            )
    print("PASS: resolve combines and stages both sides' entries in both merge directions without committing")


def test_resolve_without_trailing_newline() -> None:
    rel = "experiments/README.md"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(
            repo,
            replace_in(rel, "Run seed.", "Run seed.\n\n## B\n\nRun b."),
            replace_in(rel, "Run seed.", "Run seed.\n\n## A\n\nRun a."),
            base_edit=lambda r: (r / rel).write_text("# Reproduce\n\n## Seed\n\nRun seed.", encoding="utf-8"),
        )
        res = resolve(repo)
        assert res.returncode == 0, res.stderr
        assert (repo / rel).read_text(encoding="utf-8") == (
            "# Reproduce\n\n## Seed\n\nRun seed.\n\n## A\n\nRun a.\n\n## B\n\nRun b.\n"
        )
    print("PASS: resolve handles files that do not end in a newline")


def test_resolve_joins_blocks_and_rows() -> None:
    row = "| 2026-12-22 | T-{0} | @a | #{0} | Q | R | V | S01 |\n"
    seed = "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(
            repo,
            both(replace_in("LOG.md", seed, seed + "\n" + row.format(602)),
                 replace_in("experiments/README.md", "Run seed.\n", "Run seed.\n## B\n\nRun b.\n")),
            both(replace_in("LOG.md", seed, seed + row.format(601)),
                 replace_in("experiments/README.md", "Run seed.\n", "Run seed.\n## A\n\nRun a.\n")),
        )
        res = resolve(repo)
        assert res.returncode == 0, res.stderr
        assert (repo / "LOG.md").read_text(encoding="utf-8").endswith(seed + row.format(601) + row.format(602))
        assert "Run a.\n\n## B\n" in (repo / "experiments" / "README.md").read_text(encoding="utf-8")
    print("PASS: resolve separates sections with a blank line and keeps table rows attached")


def refuses(repo: Path, message: str, *flags: str) -> None:
    """Check that resolve refuses with this message and leaves every file and the index as they were."""
    before = snapshot(repo)
    res = resolve(repo, *flags)
    assert res.returncode == 1 and message in res.stderr, f"{message}: {res.stdout} {res.stderr}"
    assert res.stdout == "" and snapshot(repo) == before, message


def test_resolve_edits_keeps_an_edit_next_to_an_addition() -> None:
    seed = "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n"
    fixed = seed.replace("| Seed | S01", "| Fixed | S01")
    rows = {n: f"| 2026-12-22 | T-{n} | @a | [#{n}](https://example.com/pull/{n}) | Q | R | V | S01 |\n" for n in (601, 602)}
    sections = "## Seed\n\nRun seed.\n", "## Seed\n\nRun seed twice.\n"
    for main_edits, into_main in itertools.product((False, True), repeat=2):
        editor = replace_in("LOG.md", seed, fixed + rows[601 if main_edits else 602])
        adder = replace_in("LOG.md", seed, seed + rows[602 if main_edits else 601])
        rewriter = replace_in("experiments/README.md", *sections)
        section = append("experiments/README.md", "\n## T-603 · Replay\n\nRun it.\n" * main_edits + "\n## T-604 · Note\n\nRead it.\n")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            sides = both(editor, rewriter), both(adder, section)
            start_merge(repo, *(reversed(sides) if main_edits else sides), into_main=into_main)
            refuses(repo, f"LOG.md: a side changed or removed existing lines, starting at: '{seed[:60]}", *["--into-main"] * into_main)
            if into_main:
                continue
            res = resolve(repo, "--edits")
            assert res.returncode == 0 and "RESOLVED, read it before you commit: LOG.md" in res.stdout, res.stderr
            assert (repo / "LOG.md").read_text(encoding="utf-8").endswith(fixed + rows[601] + rows[602])
            text = (repo / "experiments" / "README.md").read_text(encoding="utf-8")
            assert text.startswith("# Reproduce the findings\n\n" + sections[1]) and text.endswith("\n\n## T-604 · Note\n\nRead it.\n"), text
    print("PASS: only resolve --edits keeps one side's edit of a line and what the other side added next to it")


def test_resolve_refuses_a_one_sided_deletion() -> None:
    seed = "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n"
    row = "| 2026-12-22 | T-{0} | @a | #{0} | Q | R | V | S01 |\n"
    ledger = replace_in("LOG.md", seed, row.format(601)), replace_in("LOG.md", seed, seed + row.format(602))
    page = "theories/current/page.md"
    remover, adder = replace_in(page, "Last.\n", "Another end of the page.\n"), append(page, "\nMore.\n")
    for main_removes, into_main in itertools.product((False, True), repeat=2):
        order = reversed if main_removes else tuple
        side = "main" if main_removes else "the branch"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, *order(ledger), into_main=into_main)
            refuses(repo, f"LOG.md: a side changed or removed existing lines, starting at: '{seed[:60]}", *["--into-main"] * into_main)
            if not into_main:
                refuses(repo, f"LOG.md: {side} removed or rewrote '{seed[:60]}", "--edits")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, *order((remover, adder)), into_main=into_main)
            refuses(repo, f"{page}: not a shared ledger", *["--into-main"] * into_main)
            if not into_main:
                refuses(repo, f"{page}: {side} removed or rewrote 'Last.'", "--edits")
    print("PASS: resolve refuses to drop a row or paragraph that one side removed, with and without --edits")


def test_resolve_into_main_takes_no_edits() -> None:
    page = "theories/current/page.md"
    edits = both(ledger_edit(602, "@b"), replace_in(page, "Last.\n", "Last, b.\n")), both(ledger_edit(601, "@a"), append(page, "\nMore.\n"))
    for branch_edit, main_edit in (edits, (ledger_edit(602, "@b"), ledger_edit(601, "@a"))):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, branch_edit, main_edit, into_main=True)
            refuses(repo, "--edits is for merging main into a PR branch", "--into-main", "--edits")
            if branch_edit is edits[0]:
                refuses(repo, f"{page}: not a shared ledger", "--into-main")
            else:
                assert resolve(repo, "--into-main").returncode == 0
    print("PASS: resolve --into-main never stages a page and cannot be combined with --edits")


def test_resolve_puts_rows_into_their_own_table() -> None:
    row = "| 2026-12-22 | T-602 | @b | [#602](https://example.com/pull/602) | Q | R | V | S01 |\n"
    main_row = row.replace("602", "601")
    for below in ("\n", "\nA note.\n", "\n" + LOG_TABLE_OF_SAME_WIDTH, "\nA note.\n\n| Term | Meaning |\n| --- | --- |\n| a | b |\n"):
        for rows in ("", main_row):
            with tempfile.TemporaryDirectory() as tmp:
                repo = Path(tmp)
                start_merge(repo, append("LOG.md", row), append("LOG.md", rows + below))
                before = run(["git", "show", ":1:LOG.md"], cwd=repo).stdout
                res = resolve(repo)
                assert "RESOLVED: LOG.md" in res.stdout, f"{below!r}: {res.stderr}"
                text = (repo / "LOG.md").read_text(encoding="utf-8")
                assert text.rstrip("\n") == (before + rows + row + below).rstrip("\n"), text
    print("PASS: resolve puts a row into the table it was added to when the other side wrote more below that table")


def test_replay_merges_compares_with_the_recorded_outcomes() -> None:
    for by_hand, outcome in (("", "same"), ("Lost by hand.\n", "other")):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as tools:
            repo = Path(tmp)
            start_merge(repo, ledger_edit(602, "b"), ledger_edit(601, "a"), into_main=True)
            assert resolve(repo, "--into-main").returncode == 0
            append("LOG.md", by_hand)(repo)
            run(["git", "commit", "-am", "Merge"], cwd=repo)
            for name in ("ledger_pilot.py", "replay_merges.py"):
                shutil.copy(TOOL.with_name(name), tools)
            table = Path(tools) / "replay-merges.csv"
            merge = run(["git", "rev-parse", "main"], cwd=repo).stdout.strip()
            replay = [sys.executable, "-I", str(Path(tools) / "replay_merges.py"), "main", "--ref", "main", "--since", "2000-01-01"]
            for recorded in ("same", "other"):
                table.write_text(f"into,merge,tool_of_3499,added_lines,edits\nmain,{merge},same,{recorded},{recorded}\n", encoding="utf-8")
                res = run(replay, cwd=repo)
                assert f"added_lines: 1 {outcome}\nedits: 1 {outcome}\ntool_of_3499: 1 same\n" in res.stdout, res.stdout + res.stderr
                assert ("- Lost by hand." in res.stdout) == bool(by_hand), res.stdout
                assert (res.returncode, res.stdout.strip().endswith(merge)) == ((0, False) if recorded == outcome else (1, True)), res.stdout
            assert run([*replay, "--write"], cwd=repo).returncode == 0
            assert table.read_text(encoding="utf-8").splitlines()[1:] == [f"main,{merge},same,{outcome},{outcome}"]
    print("PASS: replay_merges tells a merge the tool repeats from one it does not, and lists outcomes that differ from the recorded ones")


def test_resolve_edits_in_pages() -> None:
    rel = "theories/current/page.md"
    row_a, row_b = "| | dive? | Open, a. |\n", "| | rest? | Open, b. |\n"
    leave = "| | leave? | No sign. |\n"
    combined = {
        "rows next to each other": (
            replace_in(rel, leave, row_b + leave), replace_in(rel, leave, "| | leave? | One case. |\n" + row_a),
            PAGE.replace(leave, row_b + "| | leave? | One case. |\n" + row_a),
        ),
        "list items of two lines": (
            replace_in(rel, "- Second\n", "- Second, b\n"), replace_in(rel, "  item.\n- Second\n", "  item, a.\n- Second\n"),
            PAGE.replace("  item.\n- Second\n", "  item, a.\n- Second, b\n"),
        ),
        "nested list items": (
            replace_in(rel, "- Second\n", "  - Below the first, b\n- Second\n"), replace_in(rel, "- Second\n", "  - Below the first, a\n- Second\n"),
            PAGE.replace("- Second\n", "  - Below the first, a\n  - Below the first, b\n- Second\n"),
        ),
    }
    for name, (branch_edit, main_edit, wanted) in combined.items():
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, branch_edit, main_edit)
            res = resolve(repo, "--edits")
            assert res.returncode == 0, f"{name}: {res.stderr}"
            assert f"RESOLVED, read it before you commit: {rel}" in res.stdout, res.stdout
            assert (repo / rel).read_text(encoding="utf-8") == wanted, f"{name}: {(repo / rel).read_text(encoding='utf-8')}"
            assert run(["git", "ls-files", "-u"], cwd=repo).stdout == ""

    hunts = "| **hunts** | follow? | Not shown. |\n"
    refused = {
        "both sides changed or removed the same text: 'One.'": (
            replace_in(rel, "One.\n", "One, b.\n"), replace_in(rel, "Two.\n", "Two, a.\n"),
        ),
        "both sides changed or removed the same text: '- Second'": (
            replace_in(rel, "- Second\n", "- Second, b\n"), replace_in(rel, "- Second\n  item.", "- Second\n  item, a."),
        ),
        "both sides changed or removed the same text: '```sh'": (
            replace_in(rel, "a.py\n", "a.py --b\n"), replace_in(rel, "b.py\n", "b.py --a\n"),
        ),
        "combining would move the row '| | rest? | Open, b. |' into the group '**rests**'": (
            replace_in(rel, hunts, row_b + hunts), replace_in(rel, hunts, "| **rests** | wake? | Open. |\n" + hunts),
        ),
        "combining would leave the row '| | rest? | Open, b. |' with too many or too few cells": (
            replace_in(rel, hunts, row_b + hunts),
            both(*(replace_in(rel, ln + "\n", ln + (" --- |\n" if "---" in ln else " new |\n")) for ln in PAGE.split("\n") if ln.startswith("|"))),
        ),
        "combining would part 'More on the first.' from the list item it belongs to": (
            replace_in(rel, "- Second\n", "\n  More on the first.\n- Second\n"), replace_in(rel, "- Second\n", "- New\n- Second\n"),
        ),
        "both sides added 'A shared note.'": (
            replace_in(rel, "Last.\n", "Last.\n\nA shared note.\n\nMore, b.\n"), replace_in(rel, "Last.\n", "Last.\n\nMore, a.\n\nA shared note.\n"),
        ),
        "analysis.py: not a shared ledger": (
            replace_in("analysis.py", "base", "b"), replace_in("analysis.py", "base", "a"),
        ),
        "LOG.md: both sides changed or removed the same text: '| 2026-12-20 | W01 | @init": (
            replace_in("LOG.md", "| Seed | S01 |\n", "| Next | S01 |\n"), replace_in("LOG.md", "| Seed | S01 |\n", "| Fixed | S01 |\n"),
        ),
    }
    for message, (branch_edit, main_edit) in refused.items():
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, branch_edit, main_edit)
            refuses(repo, message, "--edits")
    print("PASS: resolve --edits combines different paragraphs and rows of a page and refuses the same one")


def snapshot(repo: Path):
    files = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts}
    return files, run(["git", "ls-files", "-s"], cwd=repo).stdout


def append(rel: str, text: str):
    def edit(repo: Path) -> None:
        with (repo / rel).open("a", encoding="utf-8") as f:
            f.write(text)
    return edit


def test_resolve_ignores_a_changed_blank_line() -> None:
    rel = "experiments/README.md"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(
            repo,
            replace_in(rel, "Run seed.\n\n", "Run seed.\nBranch line.\n"),
            replace_in(rel, "Run seed.\n\n", "Run seed.\nMain line.\n"),
            base_edit=append(rel, "\n## Next\n"),
        )
        res = resolve(repo)
        assert res.returncode == 0, res.stderr
        assert "Run seed.\nMain line.\n\nBranch line.\n## Next\n" in (repo / rel).read_text(encoding="utf-8")
    print("PASS: resolve combines a region whose only existing line is blank")


def test_resolve_keeps_text_that_looks_like_a_marker() -> None:
    rel = "experiments/README.md"
    for mark, into_main in itertools.product("=<|>", (False, True)):
        suffix = f"Heading\n{mark * 99}\nFinal note.\n"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(
                repo,
                replace_in(rel, suffix, "Branch line.\n" + suffix),
                replace_in(rel, suffix, "Main line.\n" + suffix),
                base_edit=append(rel, "\n" + suffix),
                into_main=into_main,
            )
            res = resolve(repo, *["--into-main"] * into_main)
            assert res.returncode == 0, res.stderr
            text = (repo / rel).read_text(encoding="utf-8")
            assert text.endswith("\nMain line.\n\nBranch line.\n" + suffix), text
    print("PASS: resolve keeps all text after a line that looks like a conflict marker")


def test_resolve_accepts_the_same_edit_and_a_new_heading() -> None:
    rel = "theories/failed/README.md"
    same_edit = replace_in(rel, "| F | f |", "| F | fixed |")
    seed_row = "| Failed. | Keep seed. |\n"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(
            repo,
            both(same_edit, replace_in(rel, seed_row, seed_row + "| [T-602](b.md) | B | b |\n")),
            both(same_edit, replace_in(rel, seed_row, seed_row + "| [T-601](a.md) | A | a |\n"),
                 replace_in(rel, "# Failed theories\n", "# Failed theories\n\n## Closed\n")),
            base_edit=replace_in(rel, "| [T-1 · Seed]", "| [T-0 · First](first.md) | F | f |\n| [T-9 · Other](other.md) | O | o |\n| [T-1 · Seed]"),
        )
        res = resolve(repo)
        assert res.returncode == 0, res.stderr
        text = (repo / rel).read_text(encoding="utf-8")
        assert text.count("T-0 ·") == 1 and text.index("T-601") < text.index("T-602"), text
    print("PASS: resolve accepts an identical edit on both sides and a heading main added above the table")


def test_resolve_reports_malformed_rows_after_staging() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(
            repo,
            both(ledger_edit(602, "@b"), append("theories/current/README.md", "| one | two | three |\n")),
            ledger_edit(601, "@a"),
        )
        res = resolve(repo)
        assert res.returncode == 1 and "RESOLVED: LOG.md" in res.stdout, res.stdout
        assert "TABLES FAIL: theories/current/README.md: line 5 has 3 columns (expected 2)" in res.stderr, res.stderr
        assert run(["git", "ls-files", "-u"], cwd=repo).stdout == ""
    print("PASS: resolve exits non-zero when a combined table is malformed")


def test_resolve_refusals_change_nothing() -> None:
    main_601, branch_602 = ledger_edit(601, "@a"), ledger_edit(602, "@b")
    seed_row = "| Seed | Seed | Seed | S01 |\n"
    seed_section = "## Seed\n\nRun seed.\n"

    cases = {
        "analysis.py: not a shared ledger": (
            both(branch_602, replace_in("analysis.py", "base", "b")),
            both(main_601, replace_in("analysis.py", "base", "a")),
        ),
        "LOG.md: a side changed or removed existing lines, starting at: '| 2026-12-20 | W01": (
            both(branch_602, replace_in("LOG.md", seed_row, "| Seed | Seed | Next | S01 |\n")),
            both(main_601, replace_in("LOG.md", seed_row, "| Seed | Fixed | Seed | S01 |\n")),
        ),
        "LOG.md: a side changed or removed existing lines, starting at: '| 2026-12-20 | W01 | @init": (
            both(branch_602, replace_in("LOG.md", "| 2026-12-20 | W01 | @init | #1 | Seed | Seed | Seed | S01 |\n", "")),
            both(main_601, replace_in("LOG.md", seed_row, "| Seed | Fixed | Seed | S01 |\n")),
        ),
        "theories/current/page.md: not a shared ledger": (
            replace_in("theories/current/page.md", "Two.\n", "Two.\nThree b.\n"),
            replace_in("theories/current/page.md", "Two.\n", "Two.\nThree a.\n"),
        ),
        "LOG.md: both sides added or edited the entry for PR #601": (ledger_edit(601, "@b"), main_601),
        "experiments/README.md: combining would move 'More about the seed.' under '## T-601": (
            append("experiments/README.md", "\nMore about the seed.\n"), main_601,
        ),
        "experiments/README.md: combining would move 'More on the seed again.' under '## T-602'": (
            replace_in("experiments/README.md", seed_section, "## Seed\n\n## T-602\n\nRun 602.\n\nRun seed.\n"),
            replace_in("experiments/README.md", seed_section, "## Seed\n\nMore on the seed.\n\nRun seed.\n\nMore on the seed again.\n"),
        ),
        "LOG.md: combining would join table rows of different widths": (
            append("LOG.md", "| 2026-12-22 | T-602 | @b | #602 | Q | R | V | S01 |\n"), append("LOG.md", "| a | b |\n"),
        ),
        "theories/current/README.md: both sides added or edited the entry for w05.md": (
            append("theories/current/README.md", "| [W05](w05.md) | One |\n"),
            append("theories/current/README.md", "| [W05](w05.md) | Two |\n"),
        ),
        "LOG.md: both sides added or edited the entry for T-5": (
            replace_in("LOG.md", "| --- | --- | --- | --- |\n", "| --- | --- | --- | --- |\n| T-5 | A | E | @b · #602 |\n"),
            replace_in("LOG.md", "| --- | --- | --- | --- |\n", "| --- | --- | --- | --- |\n| T-5 | B | E | @a · #601 |\n"),
        ),
        "DISCOVERY_REVIEWS.md: added or deleted on one side": (
            lambda repo: (repo / "DISCOVERY_REVIEWS.md").unlink(), main_601,
        ),
    }
    for (message, (branch_edit, main_edit)), into_main in itertools.product(cases.items(), (False, True)):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, branch_edit, main_edit, into_main=into_main)
            refuses(repo, message, *["--into-main"] * into_main)
    with tempfile.TemporaryDirectory() as tmp:
        init_repo(Path(tmp))
        res = resolve(Path(tmp))
        assert res.returncode == 1 and "no merge in progress" in res.stderr, res.stderr
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        start_merge(repo, branch_602, main_601)
        before = snapshot(repo)
        (repo / ".git" / "index.lock").touch()
        res = resolve(repo)
        assert res.returncode == 2 and "nothing resolved, files restored" in res.stderr, res.stderr
        assert res.stdout == "" and snapshot(repo) == before
    print("PASS: resolve refuses unsafe merges and leaves every file and the index unchanged")


def test_resolve_stages_only_what_it_combined() -> None:
    folder = "theories/current/"
    rel = folder + "[ab].md"  # as a pattern it names a.md and b.md as well

    def add_pages(repo: Path) -> None:
        for page in (rel, folder + "a.md"):
            (repo / page).write_text(PAGE, encoding="utf-8")
        run(["git", "add", "."], cwd=repo)

    def index(repo: Path) -> set[str]:
        return set(run(["git", "ls-files", "-s", "-z"], cwd=repo).stdout.split("\0"))

    spec = importlib.util.spec_from_file_location("ledger_pilot", TOOL)
    pilot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pilot)
    run_git = pilot.run_git
    for literal in (True, False):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(repo, append(rel, "\nFrom the branch.\n"), append(rel, "\nFrom main.\n"), base_edit=add_pages)
            append(folder + "a.md", "\nNot for this commit.\n")(repo)
            (repo / folder / "b.md").write_text("Not tracked.\n", encoding="utf-8")
            before, files = index(repo), snapshot(repo)
            if literal:
                res = resolve(repo, "--edits")
                assert res.returncode == 0, res.stderr
                assert {entry.split("\t")[1] for entry in index(repo) ^ before} == {rel}
                assert (repo / rel).read_text(encoding="utf-8") == PAGE + "\nFrom main.\n\nFrom the branch.\n"
                status = run(["git", "status", "--porcelain", "-z"], cwd=repo).stdout.split("\0")
                assert {f" M {folder}a.md", f"?? {folder}b.md"} < set(status), status
            else:
                # Without the option git stages all three. The check has to notice it and put everything back.
                pilot.run_git = lambda root, args: run_git(root, [a for a in args if a != "--literal-pathspecs"])
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
                    assert pilot.cmd_resolve(repo.resolve(), into_main=False, edits=True) == 2
                assert f"other paths: {folder}a.md, {folder}b.md" in err.getvalue(), err.getvalue()
                assert out.getvalue() == "" and snapshot(repo) == files
    print("PASS: resolve stages the files it combined by their exact names and nothing else")


def test_resolve_keeps_an_entry_under_its_heading() -> None:
    rel = "experiments/README.md"
    entries = {
        "[T-42](plan.md) is awaiting a first score.": "",
        "- [T-42 · Plan](plan.md)": "",
        "### T-42 · Plan": "\nNo score yet.\n",
    }
    for (entry, more), flags in itertools.product(entries.items(), ([], ["--into-main"], ["--edits"])):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            start_merge(
                repo, append(rel, f"\n{entry}\n{more}"), append(rel, "\n## Failed tests\n"),
                base_edit=append(rel, "\n## Awaiting results\n"), into_main="--into-main" in flags,
            )
            refuses(repo, f"{rel}: combining would move {entry!r} under '## Failed tests", *flags)
    print("PASS: resolve puts no entry under a heading of the other side, also if it names its own track")


def link_out(repo: Path, rel: str, outside: Path) -> None:
    """Move a file or folder out of the repository and leave a link to it."""
    (repo / rel).rename(outside / "target")
    (repo / rel).symlink_to(outside / "target")


def link_stages(repo: Path, rel: str, _outside: Path) -> None:
    """Record rel as a link in the index."""
    stages = run(["git", "ls-files", "-u", rel], cwd=repo).stdout
    assert stages.count("100644 ") == 3, stages
    subprocess.run(
        ["git", "update-index", "--index-info"], cwd=repo, check=True, text=True,
        input=f"0 {'0' * 40}\t{rel}\n" + stages.replace("100644 ", "120000 "),
    )


def test_resolve_refuses_links() -> None:
    cases = (
        (link_out, "LOG.md", "LOG.md"),
        (link_out, "experiments", "experiments/README.md"),
        (link_stages, "LOG.md", "LOG.md"),
    )
    for (make_link, linked, rel), into_main in itertools.product(cases, (False, True)):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as out:
            repo, outside = Path(tmp), Path(out)
            start_merge(repo, ledger_edit(602, "@b"), ledger_edit(601, "@a"), into_main=into_main)
            make_link(repo, linked, outside)

            def state():
                target = {p: p.read_bytes() for p in outside.rglob("*") if p.is_file()}
                return target, (repo / linked).is_symlink(), snapshot(repo)

            before = state()
            res = resolve(repo, *["--into-main"] * into_main)
            message = f"RESOLVE REFUSED: {rel}: not a regular file, or in a linked folder"
            assert res.returncode == 1 and message in res.stderr, f"{linked}: {res.stdout} {res.stderr}"
            assert res.stdout == "" and state() == before, linked
    print("PASS: resolve refuses linked ledgers and folders and leaves the target and the index unchanged")


def main() -> None:
    test_two_branch_zero_conflict()
    test_validation_rejects_bad_fragments()
    test_preflight_ignores_unrelated_main_files_and_catches_real_drift()
    test_build_against_real_repo_ledgers()
    test_audit_subcommand()
    test_check_tables_subcommand()
    test_resolve_combines_added_lines()
    test_resolve_without_trailing_newline()
    test_resolve_joins_blocks_and_rows()
    test_resolve_edits_keeps_an_edit_next_to_an_addition()
    test_resolve_refuses_a_one_sided_deletion()
    test_resolve_into_main_takes_no_edits()
    test_resolve_puts_rows_into_their_own_table()
    test_replay_merges_compares_with_the_recorded_outcomes()
    test_resolve_edits_in_pages()
    test_resolve_ignores_a_changed_blank_line()
    test_resolve_keeps_text_that_looks_like_a_marker()
    test_resolve_accepts_the_same_edit_and_a_new_heading()
    test_resolve_reports_malformed_rows_after_staging()
    test_resolve_refusals_change_nothing()
    test_resolve_stages_only_what_it_combined()
    test_resolve_keeps_an_entry_under_its_heading()
    test_resolve_refuses_links()
    print("All ledger_pilot tests passed.")


if __name__ == "__main__":
    main()
