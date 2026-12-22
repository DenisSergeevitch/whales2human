"""Does the truncated sw061b00 REC label matter for the audience identity test?

Added after review (post hoc check, not part of the frozen plan). S19A
labels 838 sw061b rows `sw061b00`; the S01 dialogue table splits them
into sections sw061b002/003/004. This script maps them by Tag + exact
TsTo string and checks the two facts that make the split irrelevant to
experiments/audience_identity.py, which never reads REC:

1. TsTo is one tag clock: it never decreases in file order on sw061b and
   equals the S01 TsTo exactly for every mapped row.
2. Consecutive sections are separated by more than the plan's 120 s
   history, so no case's history or 60 s window spans a section boundary.

    python3 -I experiments/audience_identity_sections.py "$D"
"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

FILES = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/sperm-whale-dialogues.csv":
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
SECTIONS = ("sw061b002", "sw061b003", "sw061b004")
HIST = Fraction(120)


def main(root):
    for name, want in FILES.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != want:
            sys.exit(f"Unexpected input: {name}")
    where = defaultdict(set)
    with open(root / "S01/sperm-whale-dialogues.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["REC"] in SECTIONS:
                where[r["TsTo"].strip()].add(r["REC"])
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig",
              newline="") as f:
        tag = [r for r in csv.DictReader(f) if r["Tag"] == "sw061b"]
    ts = [Fraction(r["TsTo"]) for r in tag]
    monotone = all(a <= b for a, b in zip(ts, ts[1:]))
    count, span = Counter(), {}
    for r in tag:
        if r["REC"] != "sw061b00":
            continue
        s = where.get(r["TsTo"].strip(), set())
        key = next(iter(s)) if len(s) == 1 else "unmatched or ambiguous"
        count[key] += 1
        t = Fraction(r["TsTo"])
        lo, hi = span.get(key, (t, t))
        span[key] = (min(lo, t), max(hi, t))
    print(f"sw061b rows {len(tag)}; TsTo non-decreasing in file order: {monotone}")
    print("sw061b00 rows by S01 section: " + ", ".join(f"{k} {count[k]}" for k in sorted(count)))
    gaps = []
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        g = span[b][0] - span[a][1]
        gaps.append(g)
        print(f"  {a} ends {float(span[a][1]):.4f} s, {b} starts {float(span[b][0]):.4f} s: "
              f"gap {float(g):.1f} s")
    ok = monotone and count["unmatched or ambiguous"] == 0 and all(g > HIST for g in gaps)
    print("Split changes no history or window (every gap > 120 s): " + str(ok))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1])))
