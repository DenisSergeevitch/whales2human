"""Offline unit tests for tools/encounters.py.

Usage:
    python3 -I tools/test_encounters.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("encounters.py")


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, check=False)


def main() -> None:
    # 1. Live tools/encounters.csv parses cleanly via CLI.
    # Note: `tools/encounters.py --self-test` is intentionally not called here
    # because it currently fails on `main` with:
    #   S06 inventory mismatch: ['S06:061a', 'S06:061c', 'S06:090c', 'S06:115a', 'S06:134a']
    # (left for a separate inventory-sync PR).
    r_live = run([])
    assert r_live.returncode == 0, r_live.stderr
    assert "Inventory check only." in r_live.stdout

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        inv = root / "encounters.csv"
        inv.write_text(
            "date,encounter,state,owner,views,uses\n"
            "2020-01-01,e1,development,,S01:a1 S19A:a2,dev\n"
            "2020-01-01,e2,development,,S01:b1,dev\n"
            "2020-01-02,e3,reserved,@alice,S01:c1,plan-1\n"
            "2020-01-03,e4,spent,,S01:d1,old-pr\n",
            encoding="utf-8",
        )

        # 2. Valid confirmed split: train on development, test on reserved with matching owner
        ok_confirm = run(["--inventory", str(inv), "--train", "S01:a1", "--test", "S01:c1", "--owner", "@alice", "--confirm"])
        assert ok_confirm.returncode == 0, ok_confirm.stderr
        assert "5 views, 4 groups." in ok_confirm.stdout

        # 3. Valid exploratory split: train on development, test on spent (without --confirm)
        ok_exp = run(["--inventory", str(inv), "--train", "S01:a1", "--test", "S01:d1"])
        assert ok_exp.returncode == 0, ok_exp.stderr

        # 4. Fail-closed checks on invalid splits
        bad_cases = [
            # Same encounter split across train and test
            (["--inventory", str(inv), "--train", "S01:a1", "--test", "S19A:a2"], "Split crosses"),
            # Same date split across train and test
            (["--inventory", str(inv), "--train", "S01:a1", "--test", "S01:b1"], "Split crosses"),
            # Training on spent group forbidden
            (["--inventory", str(inv), "--train", "S01:d1"], "Training forbidden"),
            # Reserved group with wrong owner
            (["--inventory", str(inv), "--test", "S01:c1", "--owner", "@bob", "--confirm"], "Check reservation and owner"),
            # Reserved group without --confirm
            (["--inventory", str(inv), "--test", "S01:c1", "--owner", "@alice"], "Check reservation and owner"),
            # --confirm on already-spent group
            (["--inventory", str(inv), "--test", "S01:d1", "--confirm"], "Previously viewed group"),
            # --confirm without --test
            (["--inventory", str(inv), "--train", "S01:a1", "--confirm"], "Confirmation needs a test group"),
            # Unknown view token
            (["--inventory", str(inv), "--test", "S01:nope"], "Unknown or repeated view"),
        ]
        for cli_args, expected_err in bad_cases:
            res = run(cli_args)
            assert res.returncode != 0 and expected_err in res.stderr, f"{cli_args} -> {res.returncode}: {res.stderr}"

        # 5. Fail-closed checks on malformed inventory CSVs
        bad_state = root / "bad_state.csv"
        bad_state.write_text(
            "date,encounter,state,owner,views,uses\n"
            "2020-01-01,e1,bogus,,S01:a1,dev\n",
            encoding="utf-8",
        )
        r_bs = run(["--inventory", str(bad_state)])
        assert r_bs.returncode != 0 and "Unknown state" in r_bs.stderr, r_bs.stderr

        bad_owner = root / "bad_owner.csv"
        bad_owner.write_text(
            "date,encounter,state,owner,views,uses\n"
            "2020-01-01,e1,development,@alice,S01:a1,dev\n",
            encoding="utf-8",
        )
        r_bo = run(["--inventory", str(bad_owner)])
        assert r_bo.returncode != 0 and "Only reservations need an owner" in r_bo.stderr, r_bo.stderr

        empty_inv = root / "empty.csv"
        empty_inv.write_text("date,encounter,state,owner,views,uses\n", encoding="utf-8")
        r_em = run(["--inventory", str(empty_inv)])
        assert r_em.returncode != 0 and "Empty inventory" in r_em.stderr, r_em.stderr

    print(
        "All encounters tests passed "
        "(note: tools/encounters.py --self-test is intentionally not called here "
        "due to pre-existing S06 inventory mismatch on main)."
    )


if __name__ == "__main__":
    main()
