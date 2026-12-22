"""Independent recount for experiments/rubato_overlap.py.

Different implementation path: no early break, pairs built by a full double
loop over time-sorted codas, the disputed-credit screen written from the
description rather than imported, medians from statistics. It prints the same
counts the main script reports and exits non-zero if any differ.

Run: python3 -I experiments/rubato_overlap_check.py --dominica <S01 csv>
"""
import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from statistics import mean, median

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHAPE = (0.346, 0.330, 0.166, 0.158)
DEV = {
    "sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b",
    "sw061b", "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b",
}
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}

# Expected numbers printed by the main script (2026-12-22 conventions).
# Tuples are (pairs, median, mean): the paper's 0.099 s is a mean, so both are
# checked beside each other.
EXPECT = {
    "dev": {"rows": 109, "ties": 1, "hidden": 26,
            "overlap": (304, 0.1041, 0.1197), "near": (425, 0.1122, 0.1321),
            "far": (1056, 0.0986, 0.1187)},
    "reserved": {"rows": 109, "ties": 2, "hidden": 0,
                 "overlap": (39, 0.0696, 0.0754), "near": (61, 0.0780, 0.0815),
                 "far": (135, 0.0789, 0.0901)},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    a = ap.parse_args()
    assert hashlib.sha256(open(a.dominica, "rb").read()).hexdigest() == HASH
    rows = list(csv.DictReader(open(a.dominica, encoding="utf-8-sig", newline="")))
    allrows = []
    for no, r in enumerate(rows, start=2):
        n = int(r["nClicks"])
        g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        s = float(r["TsTo"])
        allrows.append({"tag": r["REC"][:6], "role": r["Whale"], "row": no,
                        "s": s, "e": s + sum(g), "n": n, "g": g, "d": sum(g)})

    # Disputed focal credits: role 1 on two tags of one date, same click count
    # and all gaps within 2 ms (independent re-implementation).
    by_day = defaultdict(list)
    for c in allrows:
        if c["role"] == "1":
            by_day[DATES[c["tag"]]].append(c)
    bad = set()
    for day in by_day:
        group = by_day[day]
        for i in range(len(group)):
            for j in range(len(group)):
                if i >= j:
                    continue
                x, y = group[i], group[j]
                if x["tag"] == y["tag"] or x["n"] != y["n"]:
                    continue
                if max(abs(u - v) for u, v in zip(x["g"], y["g"])) < 0.002:
                    bad.add(x["row"])
                    bad.add(y["row"])

    # Target-type codas, strict later starts, skip flagged rows.
    tgts = {}
    for c in allrows:
        if c["n"] != 5:
            continue
        t = sum(c["g"])
        v = [x / t for x in c["g"]]
        if sum((p - q) ** 2 for p, q in zip(v, SHAPE)) ** 0.5 < 0.06:
            tgts.setdefault(c["tag"], []).append(c)
    bad_pairs = 0
    for split in ("dev", "reserved"):
        got = {"overlap": [], "near": [], "far": []}
        ties = hidden = 0
        for tag, cs in tgts.items():
            if (tag in DEV) != (split == "dev"):
                continue
            cs = sorted(cs, key=lambda c: c["s"])
            for i in range(len(cs)):
                for j in range(i + 1, len(cs)):
                    x, y = cs[i], cs[j]
                    if y["role"] == x["role"]:
                        continue
                    if y["s"] == x["s"]:
                        ties += 1
                        continue
                    if not (x["s"] < y["s"] <= x["s"] + 10.0):
                        continue
                    if x["row"] in bad or y["row"] in bad:
                        hidden += 1
                        bad_pairs += 1
                        continue
                    k = "overlap" if y["s"] < x["e"] else ("near" if y["s"] <= x["e"] + 3.0 else "far")
                    got[k].append(abs(x["d"] - y["d"]))
        exp = EXPECT[split]
        print(f"{split}: flagged rows {len(bad)} (expect {exp['rows']}), "
              f"ties {ties} (expect {exp['ties']}), hidden {hidden} (expect {exp['hidden']})")
        ok = (len(bad) == exp["rows"] and ties == exp["ties"] and hidden == exp["hidden"])
        for k in ("overlap", "near", "far"):
            got_n = len(got[k])
            got_m = round(median(got[k]), 4)
            got_mu = round(mean(got[k]), 4)
            print(f"  {k:8} n={got_n:4} median={got_m:.4f} mean={got_mu:.4f}  "
                  f"expect {exp[k][0]} / {exp[k][1]:.4f} / {exp[k][2]:.4f}")
            ok = ok and (got_n, got_m, got_mu) == exp[k]
        if not ok:
            print(f"  MISMATCH in {split}")
            sys.exit(1)
    print("independent recount matches")


if __name__ == "__main__":
    main()
