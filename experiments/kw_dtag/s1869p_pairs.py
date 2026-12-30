"""POST HOC, after independent review: do the 2020 killer-whale dive tables of Sidrow et al. (2025) hold two whales tagged at once?

Usage:
    python3 -I experiments/kw_dtag/s1869p_pairs.py case_study_1_data.csv

Input: case_study_1/dat/case_study_1_data.csv of the PHMM repository at commit
5e2512ff7ca29e9c84dd9ff436df850f6cca1aa8 (source S1869P, entry added by open PR #1869;
no licence stated). The file is checked against the SHA-256 that #1869 records.
Standard library only. No code of #1869 is used.

One row per dive: ID, divenum, stime (dive start, clock as given; time zone not stated).
IDs ending in 'a' or 'b' are the two cross-validation halves of one whale's record
(Sidrow et al., case study 1), so they are merged by whale. For every whale the script
prints the first and last dive start and the number of dives. For every pair of whales
it prints how long their ranges of dive starts overlap. Tag-on time is longer than the
range of dive starts, so these are lower bounds on the time both tags were on, if the
two clocks agree.
"""
import csv
import datetime as dt
import hashlib
import re
import sys
from itertools import combinations

SHA256 = "35f7cbb642a9599dcdc477662bdf78b1dfed2eaec1ef71fcca9b1eca1c835686"


def main(path):
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print("sha256", digest, "matches #1869" if digest == SHA256 else "DIFFERS from #1869")
    span = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            whale = re.fullmatch(r"([A-Z]+\d+)[ab]?", row["ID"]).group(1)
            t = dt.datetime.strptime(row["stime"], "%Y-%m-%d %H:%M:%S")
            lo, hi, n = span.get(whale, (t, t, 0))
            span[whale] = (min(lo, t), max(hi, t), n + 1)
    print("whales", len(span), "dives", sum(v[2] for v in span.values()))
    for whale, (lo, hi, n) in sorted(span.items(), key=lambda kv: kv[1][0]):
        print(f"  {whale:5s} {lo:%Y-%m-%d %H:%M} .. {hi:%Y-%m-%d %H:%M}  dives {n}")
    print("pairs of whales whose dive starts overlap, or start on the same day:")
    for a, b in combinations(sorted(span), 2):
        (a1, a2, _), (b1, b2, _) = span[a], span[b]
        minutes = (min(a2, b2) - max(a1, b1)).total_seconds() / 60
        if minutes > 0:
            print(f"  {a}-{b}: dive starts overlap for {minutes:.0f} min")
        elif a1.date() == b1.date():
            print(f"  {a}-{b}: same day, no overlap (gap {-minutes:.0f} min)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
