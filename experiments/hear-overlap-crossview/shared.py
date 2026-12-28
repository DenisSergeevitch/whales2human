"""POST HOC: are one-click 'splits' clicks that the reference tag lists in two rows?

Corrected 26 December 2026 after the second review. The first version asked whether ANY
click of the minority row lies within 1 ms of a click of the majority row (29 of 41 dev and
8 of 17 held rows). The question is about the MATCHED click (25 and 7). Both are printed.

Usage: python3 -I experiments/hear-overlap-crossview/shared.py S19A.csv out/split_rows.tsv --out DIR
For each split row (plan definition) in which fewer than two reference rows own two or
more matched clicks, ask whether every matched click outside the majority reference row
lies within 1 ms of a click of that row (same click listed twice in the reference view).
Also counts, per tag, clicks listed in two rows of the same tag (within 1 ms).
Writes DIR/shared.txt.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("splits"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d, rows, excl = R.load(a.csv)
    L = []
    P = lambda *x: L.append(" ".join(str(v) for v in x))
    tags = sorted(set(t for p in R.DEV + R.HELD for t in p))
    P("tag clicks clicks_listed_in_two_rows(<=1ms)")
    for t in tags:
        ct, own = R.tag_clicks(rows, t)
        dup = np.flatnonzero((np.diff(ct) <= 0.001) & (own[1:] != own[:-1]))
        P(t, len(ct), len(dup))
    lines = open(a.splits).read().strip().split("\n")[1:]
    tally, matched, clicks = {}, {}, {}
    for ln in lines:
        role, date, view, ref, line, status, n, lag, owners, strict = ln.split("\t")
        if strict == "1":
            continue
        k = int(line) - 2
        cnt = {int(x.split(":")[0]) - 2: int(x.split(":")[1]) for x in owners.split(";")}
        major = max(cnt, key=cnt.get)
        minors = [q for q in cnt if q != major]
        dup = 0
        for q in minors:
            if np.min(np.abs(rows[q]["clicks"][:, None] - rows[major]["clicks"][None])) <= 0.001:
                dup += 1
        key = (role, status, "minor_click_also_in_major_row" if dup == len(minors) else "minor_click_unique")
        tally[key] = tally.get(key, 0) + 1
        if (view, ref) not in clicks:
            bt, own = R.tag_clicks(rows, ref)
            clicks[(view, ref)] = bt - R.offset(rows, view, ref)[0], own
        bt, own = clicks[(view, ref)]
        idx = [R.nearest(x + float(lag), bt) for x in rows[k]["clicks"]]
        foreign = [i for i in idx if i is not None and own[i] != major]
        mt = bt[own == major]
        twice = all(np.abs(mt - bt[i]).min() <= 0.001 for i in foreign)
        key = (role, status, "matched_click_also_in_major_row" if twice else "matched_click_unique")
        matched[key] = matched.get(key, 0) + 1
    P("non-strict split rows, matched click (corrected 2026-12-26): role status kind count")
    for kk, v in sorted(matched.items()):
        P(*kk, v)
    P("first version, any click of the minority row (too wide): role status kind count")
    for kk, v in sorted(tally.items()):
        P(*kk, v)
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "shared.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
