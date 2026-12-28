"""Checks chosen AFTER the score (post hoc, exploratory): how fragile is B1?

Usage: python3 -I after.py S02/pacific_coda_data.csv S05/Haifa_annotations.csv
"""
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recheck as R  # noqa: E402


def cand_tol(calls, tol, exact=False):
    """As recheck.candidates(tempo=True) with a chosen limit on the pre-trigger gap."""
    by_date = defaultdict(list)
    for c in calls:
        by_date[c.date].append(c)
    res = {}
    for d, grp in by_date.items():
        fc, edges = [], []
        for c in grp:
            if c.t is None:
                continue
            t = c.t
            el = sum(c.gaps[:t + 1])
            ps = []
            for h in grp:
                if len(h.gaps) < t + 1 or max(h.gaps[7:t + 1]) >= 0.100:
                    continue
                de = abs(sum(h.gaps[:t + 1]) - el)
                dp = abs(h.pace - c.pace)
                if de <= 0.100 and dp <= 0.010:
                    if exact:
                        diff = abs(Decimal(repr(h.gaps[t - 1])) - Decimal(repr(c.gaps[t - 1])))
                        if diff > Decimal(str(tol)):
                            continue
                    elif abs(h.gaps[t - 1] - c.gaps[t - 1]) > tol:
                        continue
                    ps.append((de + 4 * dp, h.row, h))
            if not ps:
                continue
            ps.sort(key=lambda x: (x[0], x[1]))
            near = ps[:3]
            fh = R.hit_at(c, t)
            fc.append((c, fh, sum(R.hit_at(h, t) for _, _, h in near) / len(near)))
            for _, _, h in near:
                edges.append((c.row, h.row, fh - R.hit_at(h, t)))
        if fc:
            res[d] = (fc, edges)
    return res


def summarize(cand, label):
    per = {d: R.solve(e) for d, (fc, e) in sorted(cand.items())}
    nf = sum(len(fc) for fc, _ in cand.values())
    hits = sum(fh for fc, _ in cand.values() for _, fh, _ in fc)
    exp = sum(x for fc, _ in cand.values() for _, _, x in fc)
    P = sum(v[0] for v in per.values())
    LO = sum(v[1] for v in per.values())
    HI = sum(v[2] for v in per.values())
    drop = [LO - v[1] for v in per.values()]
    print(f"{label}: {hits}/{nf} vs {exp:.2f}, {len(per)} dates, pairs {P}, "
          f"{LO:+d} to {HI:+d}; min after removing one date {min(drop):+d} to {max(drop):+d}")
    return per


def main(s02, s05):
    calls = R.load_s02(s02)
    print("== B1 limit on the pre-trigger gap (post hoc) ==")
    for tol in (0.005, 0.010 - 1e-9, 0.010, 0.010 + 1e-9, 0.015, 0.020, 0.030):
        summarize(cand_tol(calls, tol), f"S02 limit {tol * 1000:.6f} ms")
    summarize(cand_tol(calls, 0.010, exact=True), "S02 limit 10 ms, exact decimals of printed values")

    print("\n== Pairs on B1 dates with a nonzero minimum (limit 10 ms, floats) ==")
    cand = cand_tol(calls, 0.010)
    for d, (fc, edges) in sorted(cand.items()):
        sz, lo, hi = R.solve(edges)
        if lo != 0:
            for c, fh, e in fc:
                print(f"  {d} forecast row {c.row} loc {c.loc} t={c.t} clicks {len(c.gaps) + 1} "
                      f"hit {fh} peer expectation {e:.2f}")
            for a, b, s in edges:
                print(f"     pair {a}-{b} score {s:+d}")

    print("\n== B1 on S05 at other limits (post hoc) ==")
    birth, _ = R.load_s05(s05, withhold=True)
    for tol in (0.005, 0.010, 0.020):
        summarize(cand_tol(birth, tol), f"S05 withheld limit {tol * 1000:.0f} ms")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
