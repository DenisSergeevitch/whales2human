#!/usr/bin/env python3
"""Runs a finished program as if the dialogue times of tag 133a were right.

    python3 -I experiments/dive-state-clock/right_clock.py PROGRAM [ARGUMENTS ...]

The 52 codas of sw133a stand 7,446.3355 s late in the dialogue table of S01 (tools/known-faults.csv, dialogue-133a-clock, @HiGal #79 and
@antonakulov #295). No file is changed, so a program that checks the SHA-256 of its table still runs. The seconds are taken off while the rows
are read, by csv.DictReader or pandas.read_csv, in a table with the columns `REC` and `TsTo` and no `Tag` (S19A has one, and its times are right).
Rows read in another way stay as they are: the number of rows put right comes last on stderr. The form follows experiments/hour-early/hour.py."""
import csv
import os
import runpy
import sys

TAG, LATE = "sw133a", 7446.3355
done = [0]


def by_csv():
    old = csv.DictReader.__next__

    def new(self):
        r = old(self)
        if "Tag" not in r and "TsTo" in r and (r.get("REC") or "").startswith(TAG):
            r["TsTo"] = repr(float(r["TsTo"]) - LATE)
            done[0] += 1
        return r
    csv.DictReader.__next__ = new


def by_pandas():
    import pandas
    old = pandas.read_csv

    def new(*a, **k):
        d = old(*a, **k)
        if hasattr(d, "columns") and {"REC", "TsTo"} <= set(d.columns) and "Tag" not in d.columns:
            rows = d["REC"].astype(str).str.startswith(TAG)
            d.loc[rows, "TsTo"] -= LATE
            done[0] += int(rows.sum())
        return d
    pandas.read_csv = new


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "--help":
        print(__doc__)
        sys.exit(0 if sys.argv[1:] else 2)
    by_csv()
    try:
        by_pandas()
    except ImportError:                                        # a program that needs it will say so itself
        pass
    program = sys.argv[1]
    sys.argv = sys.argv[1:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(program)))
    try:
        runpy.run_path(program, run_name="__main__")
    finally:
        sys.stdout.flush()
        print(f"rows put right: {done[0]}", file=sys.stderr)
