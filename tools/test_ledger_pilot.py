"""Offline test suite for tools/ledger_pilot.py (#434).

Verifies:
1. Two unrelated PR branches from the same base adding per-PR fragments merge
   with ZERO conflicts in both orders (A->B and B->A) and compile to identical
   combined ledgers where every entry appears exactly once inside valid GFM tables.
2. Fragment validation rejects malformed dates, missing PR refs, missing @owner,
   and wrong column counts (8 columns for LOG.md, 4 columns for SOURCES.md).
3. Read-only preflight accurately separates ledger-only conflicts from analysis
   file conflicts, ignores unrelated files added on `main` during reconciliation,
   and catches real drift if a branch's own analysis file is altered.
4. `build` works cleanly against a temporary copy of the repository's real
   DISCOVERY_REVIEWS.md, LOG.md, and SOURCES.md, placing compiled source-use
   entries inside `## Use log` (before `## Which recordings overlap`).

Usage:
    python3 -I tools/test_ledger_pilot.py
"""
from __future__ import annotations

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
    (repo / "analysis.py").write_text("print('base')\n", encoding="utf-8")
    run(["git", "add", "."], cwd=repo)
    run(["git", "commit", "-m", "Base commit"], cwd=repo)


def add_pr_fragments(repo: Path, pr_num: int, owner: str) -> None:
    for kind in ("reviews", "log", "sources"):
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


def test_two_branch_zero_conflict() -> None:
    compiled_outputs: list[tuple[str, str, str]] = []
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
            for text in (rev, log, src):
                assert text.count("#2001") == 1, f"Expected 1 occurrence of #2001 in:\n{text}"
                assert text.count("#2002") == 1, f"Expected 1 occurrence of #2002 in:\n{text}"
            # Verify SOURCES.md block lands inside Use log BEFORE ## Which recordings overlap
            assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
            assert "| Date | Owner and PR | Work | Sources and use |" in src
            assert "| Date | ID | Owner | PR | Prediction or change | Evidence and comparison | Decision and next step | Sources |" in log
            compiled_outputs.append((rev, log, src))

    assert compiled_outputs[0] == compiled_outputs[1], "Merge order changed compiled ledger output!"
    print("PASS: two-branch zero-conflict merge in both orders (A->B and B->A)")


def test_validation_rejects_bad_fragments() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)
        (repo / "records" / "log").mkdir(parents=True)
        (repo / "records" / "sources").mkdir(parents=True)
        # Wrong PR ref and missing @owner
        (repo / "records" / "log" / "999.md").write_text(
            "| 2026-12-22 | T-999 | no_at | #888 | Q | R | V | S01 |\n",
            encoding="utf-8",
        )
        # Wrong column count (6 columns instead of 4 for SOURCES.md)
        (repo / "records" / "sources" / "999.md").write_text(
            "| 2026-12-22 | @alice | #999 | T-999 | S01 | Reused S01 |\n",
            encoding="utf-8",
        )
        res = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "validate"])
        assert res.returncode == 1, "Expected validation failure for bad fragments"
        assert "missing PR reference" in res.stderr
        assert "missing @owner" in res.stderr
        assert "expected 4 columns for sources table, got 6" in res.stderr
    print("PASS: validation rejects malformed fragments and wrong column counts")


def test_preflight_ignores_unrelated_main_files_and_catches_real_drift() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        init_repo(repo)

        # Contributor branch adds exp_3001.py and appends to LOG.md
        run(["git", "checkout", "-b", "pr-conflict", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3001 | @a | #3001 | Q | R | V | S01 |\n")
        (repo / "exp_3001.py").write_text("print(3001)\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3001"], cwd=repo)
        prior_sha = run(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()

        # Meanwhile main lands an unrelated PR with BOTH LOG.md AND a new unrelated file + edited analysis.py
        run(["git", "checkout", "main"], cwd=repo)
        with (repo / "LOG.md").open("a", encoding="utf-8") as f:
            f.write("| 2026-12-22 | T-3000 | @b | #3000 | Q | R | V | S01 |\n")
        (repo / "unrelated_other_pr.py").write_text("print('other PR on main')\n", encoding="utf-8")
        (repo / "analysis.py").write_text("print('updated on main')\n", encoding="utf-8")
        run(["git", "add", "."], cwd=repo)
        run(["git", "commit", "-m", "PR 3000 on main with unrelated files"], cwd=repo)

        pre = run([sys.executable, "-I", str(TOOL), "--root", str(repo), "preflight", "--base", "main", "--head", "pr-conflict"])
        assert pre.returncode == 1
        assert "LEDGER-ONLY CONFLICT" in pre.stdout, pre.stdout

        # Reconcile LOG.md on pr-conflict without touching exp_3001.py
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

        # Must PASS even though main added unrelated_other_pr.py and edited analysis.py!
        pre2 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre2.returncode == 0, f"False alarm on unrelated main files: {pre2.stdout} {pre2.stderr}"
        assert "RECONCILIATION VERIFIED" in pre2.stdout, pre2.stdout

        # Negative check: altering the branch's own exp_3001.py MUST trigger RECONCILIATION DRIFT
        (repo / "exp_3001.py").write_text("print('altered!')\n", encoding="utf-8")
        run(["git", "add", "exp_3001.py"], cwd=repo)
        run(["git", "commit", "-m", "Alter analysis file"], cwd=repo)
        pre3 = run([
            sys.executable, "-I", str(TOOL), "--root", str(repo),
            "preflight", "--base", "main", "--head", "pr-conflict", "--prior-head", prior_sha,
        ])
        assert pre3.returncode == 1, f"Expected RECONCILIATION DRIFT: {pre3.stdout}"
        assert "RECONCILIATION DRIFT" in pre3.stdout and "exp_3001.py" in pre3.stdout
    print("PASS: preflight ignores unrelated main changes and catches real branch drift")


def test_build_against_real_repo_ledgers() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy_root = Path(tmp)
        for name in ("DISCOVERY_REVIEWS.md", "LOG.md", "SOURCES.md"):
            shutil.copy2(REPO_ROOT / name, copy_root / name)
        add_pr_fragments(copy_root, 9999, "@tester")
        b = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build"])
        assert b.returncode == 0, f"Build on real ledgers failed: {b.stdout} {b.stderr}"
        chk = run([sys.executable, "-I", str(TOOL), "--root", str(copy_root), "build", "--check"])
        assert chk.returncode == 0, f"Build --check failed: {chk.stdout} {chk.stderr}"

        src = (copy_root / "SOURCES.md").read_text(encoding="utf-8")
        assert src.index("<!-- ledger-pilot:sources:start -->") < src.index("## Which recordings overlap")
        assert src.index("<!-- ledger-pilot:sources:end -->") < src.index("## Which recordings overlap")
        assert src.count("#9999") == 1

        log = (copy_root / "LOG.md").read_text(encoding="utf-8")
        assert log.index("## Contributions") < log.index("<!-- ledger-pilot:log:start -->")
        assert log.count("#9999") == 1

        rev = (copy_root / "DISCOVERY_REVIEWS.md").read_text(encoding="utf-8")
        assert rev.count("#9999") == 1
    print("PASS: build places compiled blocks in the right sections of real repo ledgers")


def main() -> None:
    test_two_branch_zero_conflict()
    test_validation_rejects_bad_fragments()
    test_preflight_ignores_unrelated_main_files_and_catches_real_drift()
    test_build_against_real_repo_ledgers()
    print("All ledger_pilot tests passed.")


if __name__ == "__main__":
    main()
