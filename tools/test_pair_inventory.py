"""Offline unit tests for tools/check_pair_inventory.py.

Usage:
    python3 -I tools/test_pair_inventory.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("check_pair_inventory.py")
HEADER = "group,fresh,split_checked,source_verified,clock_bounded,both_tempos,motion_a,motion_b,prior_coverage,followup_coverage"


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, check=False)


def main() -> None:
    # 1. Built-in --self-test passes
    r_self = run(["--self-test"])
    assert r_self.returncode == 0 and "Blinded inventory examples passed" in r_self.stdout, r_self.stderr

    # 2. No arguments fails closed
    r_none = run([])
    assert r_none.returncode != 0 and "Supply a local CSV or --self-test" in r_none.stderr, r_none.stderr

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 3. Valid CSV with one candidate and one non-candidate (multiple reasons)
        good = root / "good.csv"
        good.write_text(
            f"{HEADER}\n"
            "g1,yes,yes,yes,yes,yes,yes,yes,yes,yes\n"
            "g2,no,yes,yes,unknown,yes,yes,yes,yes,yes\n",
            encoding="utf-8",
        )
        r_good = run([str(good)])
        assert r_good.returncode == 0, r_good.stderr
        assert "groups 2 candidates 1" in r_good.stdout, r_good.stdout
        assert "'fresh': 1" in r_good.stdout and "'clock_bounded': 1" in r_good.stdout, r_good.stdout

        # 4. Fail-closed checks: extra outcome column, duplicate group, bad flag, bad group key, empty CSV
        bad_header = root / "bad_header.csv"
        bad_header.write_text(f"{HEADER},outcome\ng1,yes,yes,yes,yes,yes,yes,yes,yes,yes,1\n", encoding="utf-8")
        r_bh = run([str(bad_header)])
        assert r_bh.returncode != 0 and "Expected " in r_bh.stderr, r_bh.stderr

        dup_group = root / "dup.csv"
        dup_group.write_text(
            f"{HEADER}\n"
            "g1,yes,yes,yes,yes,yes,yes,yes,yes,yes\n"
            "g1,yes,yes,yes,yes,yes,yes,yes,yes,yes\n",
            encoding="utf-8",
        )
        r_dup = run([str(dup_group)])
        assert r_dup.returncode != 0 and "One row per independent group" in r_dup.stderr, r_dup.stderr

        bad_flag = root / "bad_flag.csv"
        bad_flag.write_text(f"{HEADER}\ng1,maybe,yes,yes,yes,yes,yes,yes,yes,yes\n", encoding="utf-8")
        r_bf = run([str(bad_flag)])
        assert r_bf.returncode != 0 and "Bad flags" in r_bf.stderr, r_bf.stderr

        bad_key = root / "bad_key.csv"
        bad_key.write_text(f"{HEADER}\nbad group!,yes,yes,yes,yes,yes,yes,yes,yes,yes\n", encoding="utf-8")
        r_bk = run([str(bad_key)])
        assert r_bk.returncode != 0 and "Check header and anonymous group key" in r_bk.stderr, r_bk.stderr

        empty = root / "empty.csv"
        empty.write_text(f"{HEADER}\n", encoding="utf-8")
        r_em = run([str(empty)])
        assert r_em.returncode != 0 and "Empty inventory" in r_em.stderr, r_em.stderr

    print("All check_pair_inventory tests passed.")


if __name__ == "__main__":
    main()
