"""POST HOC diagnostic, written after the first two runs of score.py (25 Dec 2026). No verdict depends on it.

    python3 -I experiments/cause-logged-listener/diag.py S19A_CSV S06_DIR

1. For every A-own coda (no eligibility), is there any listener-tag row within 1 s of the expected arrival,
   and a strict copy (same click count, intervals within 2 ms)?
2. Chance: the same 'any row within 1 s' at decoy arrivals shifted by +-30, +-60, +-90 s.
3. On the 160 eligible rows of score.py: what the 1-s window holds when no strict copy exists.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

SHIFTS = (-90, -60, -30, 30, 60, 90)


def main():
    csv_path, s06dir = sys.argv[1:3]
    score.check_hash(csv_path)
    rows = score.load(csv_path)
    print("1-2. All A-own codas, no eligibility")
    print("  direction                  n  any<=1s  strict  decoy any<=1s (mean of 6 shifts)")
    tot = Counter()
    for a, b, off, date in score.PAIRS:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            other = [d for d in rows[Y] if not d["focal"]]
            starts = np.array([d["s"] for d in other])
            n = anyc = strict = 0
            dec = []
            for c in rows[X]:
                if not c["focal"]:
                    continue
                arr = c["s"] + conv
                n += 1
                near = [d for d in other if abs(d["s"] - arr) <= 1.0]
                anyc += bool(near)
                strict += any(score.same_call(c, d) for d in near) or any(
                    score.same_call(c, d) and abs(d["s"] - arr) <= 2 for d in rows[Y] if d["focal"])
                dec.append(np.mean([np.any(np.abs(starts - (arr + s)) <= 1.0) for s in SHIFTS]))
            tot["n"] += n; tot["any"] += anyc; tot["strict"] += strict; tot["dec"] += sum(dec)
            print(f"  {date} {X}->{Y:10s} {n:4d}  {anyc:5d}  {strict:5d}   {np.mean(dec) if dec else float('nan'):.3f}")
    print(f"  total {tot['n']}: any {tot['any']}, strict (incl. double credit) {tot['strict']}, decoy rate {tot['dec']/tot['n']:.3f}")

    depth = {t: score.depth_series(s06dir, t) for a, b, _, _ in score.PAIRS for t in (a, b)}
    data = score.build(rows, depth, strict=False)
    data_s = score.build(rows, depth, strict=True)
    print("\n3. Eligible rows without a strict copy: what the 1-s window on the listener tag holds")
    kinds = Counter()
    for a, b, off, date in score.PAIRS:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            other = [d for d in rows[Y] if not d["focal"]]
            keyset = {(r["dirn"], round(r["depthB"], 3), r["nclicks"]) for r in data_s if r["L"] == 0 and r["dirn"] == f"{X}->{Y}"}
            for c in rows[X]:
                if not c["focal"]:
                    continue
                arr = c["s"] + conv
                near = [d for d in other if abs(d["s"] - arr) <= 1.0]
                if not near or any(score.same_call(c, d) for d in near):
                    continue
                dB = score.at(depth[Y], arr)
                if (f"{X}->{Y}", round(dB, 3), c["n"]) not in keyset:
                    continue
                if any(d["n"] == c["n"] for d in near):
                    kinds["same click count, an interval differs by > 2 ms"] += 1
                elif any(d["n"] < c["n"] for d in near):
                    kinds["fewer clicks on the listener tag"] += 1
                else:
                    kinds["more clicks on the listener tag"] += 1
    for k, v in kinds.most_common():
        print(f"  {k:50s} {v}")
    print(f"  (score.py strict L=0 rows: {sum(1 - r['L'] for r in data_s)}; primary rows {len(data)})")

    print("\n4. Copy within 1 s on the listener tag, by the first eligibility step a coda fails (score.py order)")
    tab = Counter()
    for a, b, off, date in score.PAIRS:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            cX, cY = rows[X], rows[Y]
            ownY = [d for d in cY if d["focal"]]
            other = [d for d in cY if not d["focal"]]
            spanX, spanY = (cX[0]["s"], cX[-1]["s"]), (cY[0]["s"], cY[-1]["s"])
            for c in cX:
                if not c["focal"]:
                    continue
                s, arr = c["s"], c["s"] + conv
                copy = any(abs(d["s"] - arr) <= 1.0 for d in other)
                if any(score.same_call(c, d) and abs(d["s"] - arr) <= 2 for d in ownY):
                    why = "credited to both wearers"
                elif not (spanY[0] <= arr - 60 and spanY[1] >= arr + 30):
                    why = "outside listener's annotated span"
                elif not (spanX[0] <= s - 60 and spanX[1] >= s + 30):
                    why = "outside caller's annotated span"
                elif not (score.at(depth[X], s) >= 5 and score.at(depth[Y], arr) >= 5):
                    why = "a whale shallower than 5 m"
                else:
                    why = "eligible"
                tab[(why, copy)] += 1
    for why in ["credited to both wearers", "outside listener's annotated span", "outside caller's annotated span",
                "a whale shallower than 5 m", "eligible"]:
        print(f"  {why:36s} copy {tab[(why, True)]:4d}   no copy {tab[(why, False)]:4d}")

    # POST HOC after review (25 Dec 2026): parts 5 and 6.
    print("\n5. 'Outside listener's annotated span' split: truly outside first..last row vs only inside the -60/+30 s margin")
    sp = Counter()
    for a, b, off, date in score.PAIRS:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            cX, cY = rows[X], rows[Y]
            ownY = [d for d in cY if d["focal"]]
            other = [d for d in cY if not d["focal"]]
            lo, hi = cY[0]["s"], cY[-1]["s"]
            for c in cX:
                if not c["focal"]:
                    continue
                arr = c["s"] + conv
                if any(score.same_call(c, d) and abs(d["s"] - arr) <= 2 for d in ownY):
                    continue
                if lo <= arr - 60 and hi >= arr + 30:
                    continue
                where = "truly outside" if (arr < lo or arr > hi) else "inside span, within margin"
                sp[(where, any(abs(d["s"] - arr) <= 1.0 for d in other))] += 1
    for w in ("truly outside", "inside span, within margin"):
        print(f"  {w:30s} copy {sp[(w, True)]:4d}   no copy {sp[(w, False)]:4d}")

    print("\n6. Clock: spread of start differences of strict matched codas around the listed constant (s)")
    for a, b, off, date in score.PAIRS:
        res = np.array([d["s"] - c["s"] - off for c in rows[a] if c["ok"] and c["n"] >= 3
                        for d in rows[b] if score.same_call(c, d) and abs(d["s"] - c["s"] - off) <= 2])
        print(f"  {date}: n {len(res)}  median {np.median(res):+.3f}  5-95% {np.percentile(res, 5):+.3f} to "
              f"{np.percentile(res, 95):+.3f}  max |res| {np.max(np.abs(res)):.3f}  share > 1 s {np.mean(np.abs(res) > 1):.3f}")

    print("\n7. Strict exposure: listener calls within 10 s, split by the listener calling while the call arrives")
    for L in (1, 0):
        for ov in (0, 1):
            g = [r["y"] for r in data_s if r["L"] == L and r["overlapB"] == ov]
            print(f"  L-strict={L} overlapB={ov}: {sum(g)}/{len(g)}")


if __name__ == "__main__":
    main()
