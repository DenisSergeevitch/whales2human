"""Post hoc, after the independent pre-publication review (26 December 2026).

Nothing here votes on the verdict. It asks three things.
1. How much of B1's smaller advantage is a change of forecasts, and how much
   is the tempo match on the same forecasts? How much room did B1 leave?
2. Which numbers of #2656 did recheck.py, after.py and check2.py not compute?
3. What do exact decimals change when every comparison uses them?
4. Added after a second review the same day: how do the gaps before the
   trigger compare between forecasts and their W01 peers, and where does the
   tempo match take its hits?

Parts 1 and 2 use the frozen recheck.py for loading, peers and bounds. Part 3
reads the file again and compares fractions of the printed decimals.
Usage: python3 -I followup.py S02/pacific_coda_data.csv S05/Haifa_annotations.csv
"""
import csv
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as Fr
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import after as A  # noqa: E402
import recheck as R  # noqa: E402

TWINS = (19537, 19539)


def in_gal(c):
    return c.loc == "GAL" and c.year == "2013"


def in_og(c):
    return c.loc == "JPN_Og" and c.year in ("2007", "2008")


def table(cand):
    """row -> (call, hit, peer expectation, [peer hits]) over all dates."""
    out = {}
    for fc, edges in cand.values():
        scores = defaultdict(list)
        for a, _, s in edges:
            scores[a].append(s)
        for c, fh, e in fc:
            out[c.row] = (c, fh, e, [fh - s for s in scores[c.row]])
    return out


def keep_rows(cand, rows):
    res = {}
    for d, (fc, edges) in cand.items():
        f2 = [x for x in fc if x[0].row in rows]
        if f2:
            res[d] = (f2, [e for e in edges if e[0] in rows])
    return res


def line(cand, label):
    nf = sum(len(fc) for fc, _ in cand.values())
    hits = sum(fh for fc, _ in cand.values() for _, fh, _ in fc)
    exp = float(sum(e for fc, _ in cand.values() for _, _, e in fc))
    b = [R.solve(e) for _, e in cand.values()]
    n, lo, hi = (sum(x[i] for x in b) for i in range(3))
    print(f"{label}: {hits}/{nf} vs {exp:.2f}, advantage {hits - exp:+.2f}, "
          f"{len(cand)} dates, pairs {n}, {lo:+d} to {hi:+d}")
    return hits - exp


def same_forecasts(calls, name, find=R.candidates):
    old, new = find(calls), find(calls, tempo=True)
    told, tnew = table(old), table(new)
    kept, dropped = set(tnew), set(told) - set(tnew)
    assert kept <= set(told)
    a = line(old, f"{name} all matched forecasts, W01 peers")
    b = line(keep_rows(old, kept), f"{name} the {len(kept)} that B1 keeps, W01 peers")
    c = line(new, f"{name} the same {len(kept)}, B1 peers")
    line(keep_rows(old, dropped), f"{name} the {len(dropped)} without a B1 peer, W01 peers")
    print(f"{name} advantage lost {a - c:.2f}: {a - b:.2f} with the dropped forecasts "
          f"({100 * (a - b) / (a - c):.0f}%), {b - c:.2f} from changing peers on the kept ones")
    for lab, t in (("W01 peers, all", told), ("B1 peers", tnew)):
        full = sum(all(p) for *_, p in t.values())
        room = sorted(r for r, (*_, p) in t.items() if not all(p))
        win = sum(h for r, (_, h, _, _) in t.items() if r in room)
        long = {r for r, (c, *_) in t.items() if len(c.gaps) >= 11}
        print(f"{name} {lab}: every peer hits in {full} of {len(t)} forecasts; "
              f"at least one misses in {len(room)}, of which the forecast hits {win}"
              + (f" (rows {', '.join(map(str, room))})" if len(room) <= 10 else "")
              + f"; {len(long)} forecasts have 12 or more clicks and could miss")
    return old, new, told, tnew


def part1(calls, birth):
    print("== 1. Same forecasts, two sets of peers ==")
    old, new, told, tnew = same_forecasts(calls, "S02")
    og = [r for r, (c, *_) in told.items() if in_og(c)]
    gal = [r for r, (c, *_) in told.items() if in_gal(c)]
    print(f"S02 Ogasawara 2007-08: {len(og)} matched, {sum(r in tnew for r in og)} left under B1; "
          f"Galapagos 2013: {len(gal)} matched, {sum(r in tnew for r in gal)} left")
    print("S02 dates with a nonzero minimum under the W01 peers, and under B1:")
    for d, (_, e) in sorted(old.items()):
        lo = R.solve(e)[1]
        if lo:
            print(f"  {d}: {lo:+d}, B1 " + (f"{R.solve(new[d][1])[1]:+d}" if d in new else "no peer"))
    same_forecasts(birth, "S05 withheld")
    print("S02 limit on the gap before the trigger:")
    for ms in range(4, 11):
        A.summarize(A.cand_tol(calls, ms / 1000), f"  {ms} ms")


def min_at_size(edges, size):
    nodes = {u: i for i, u in enumerate(sorted({x for e in edges for x in e[:2]}))}
    m = len(edges)
    M = np.zeros((len(nodes), m))
    for j, (a, b, _) in enumerate(edges):
        M[nodes[a], j] = M[nodes[b], j] = 1
    r = milp(np.array([e[2] for e in edges], float), integrality=np.ones(m), bounds=Bounds(0, 1),
             constraints=[LinearConstraint(M, 0, 1), LinearConstraint(np.ones((1, m)), size, size)])
    assert r.success
    return int(round(r.fun))


def largest_tie(cand):
    """Most disjoint pairs whose summed score can be zero or less."""
    best = {0: 0}
    for _, edges in cand.values():
        low = [min_at_size(edges, k) for k in range(R.solve(edges)[0] + 1)]
        nxt = {}
        for n, s in best.items():
            for k, v in enumerate(low):
                nxt[n + k] = min(nxt.get(n + k, 10**6), s + v)
        best = nxt
    return max(n for n, s in best.items() if s <= 0)


def part2(path, calls):
    print("\n== 2. Numbers of #2656 not computed by the first three programs ==")
    with open(path, encoding="utf-8-sig", newline="") as f:
        sizes = [max([i for i in range(1, 31) if float(r[f"ICI{i}"] or 0)], default=0)
                 for r in csv.DictReader(f)]
    print(f"Rows {len(sizes)}, reaching nine clicks {sum(n >= 8 for n in sizes)}, "
          f"dates with an eligible row {len({c.date for c in calls})}")
    line(R.candidates([c for c in calls if not in_gal(c)], cap=None), "Every eligible peer, without GAL 2013")
    line(R.candidates([c for c in calls if not in_og(c)], cap=None), "Every eligible peer, without JPN_Og 2007-08")
    cand = R.candidates(calls)
    print(f"Largest set that can tie, nearest three: {largest_tie(cand)}")
    lose = {d: len({a for a, _, x in edges if x < 0}) for d, (_, edges) in cand.items()}
    print(f"Dates with a losing pair {sum(n > 0 for n in lose.values())}, "
          f"most forecasts with a losing peer on one date {max(lose.values())}")
    peers = [b for _, edges in cand.values() for _, b, _ in edges]
    matched = set(table(cand))
    print(f"Peers used repeatedly {sum(peers.count(p) > 1 for p in set(peers))}, "
          f"peers that also make a matched forecast {len(set(peers) & matched)}")
    rest = [c for c in calls if not in_gal(c) and not in_og(c) and c.date != "2007-02-09"]
    line(R.candidates(rest), "Without both efforts and without 2007-02-09")
    print(f"Rows {TWINS[0]} and {TWINS[1]}, almost the same coda:")
    for out in ((TWINS[0],), (TWINS[1],), TWINS):
        sub = [c for c in calls if c.row not in out]
        lab = "  without " + " and ".join(map(str, out))
        line(R.candidates(sub), lab + ", W01 peers")
        line(R.candidates(sub, tempo=True), lab + ", B1 peers")


def exact_calls(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            g = [Fr(Decimal(v)) if v else Fr(0) for k, v in r.items() if k.startswith("ICI")]
            while g and g[-1] == 0:
                g.pop()
            q = g[:8]
            if len(q) < 8 or min(q) < Fr("0.01499999") or max(q[:2]) > Fr("0.2300001"):
                continue
            big = 1 if q[1] > q[0] else 0
            six = sorted(q[big + 1:big + 7] if q[big] >= Fr("0.0999999999") else q[:6])
            pace = (six[2] + six[3]) / 2
            if not Fr("0.030") <= pace <= Fr("0.060"):
                continue
            c = R.Call(n, r["date"], r["loc"], r["date"][:4], g, pace)
            c.t = next((i for i in range(7, len(g)) if g[i] >= Fr("0.100")), None)
            out.append(c)
    return out


def exact_candidates(calls, cap=3, tempo=False):
    days = defaultdict(list)
    for c in calls:
        days[c.date].append(c)
    res = {}
    for d, group in days.items():
        fc, edges = [], []
        for c in (x for x in group if x.t is not None):
            k = c.t + 1
            near = []
            for h in group:
                if len(h.gaps) < k or (h.t is not None and h.t < k):
                    continue
                de, dp = abs(sum(h.gaps[:k]) - sum(c.gaps[:k])), abs(h.pace - c.pace)
                if de > Fr("0.100") or dp > Fr("0.010"):
                    continue
                if tempo and abs(h.gaps[k - 2] - c.gaps[k - 2]) > Fr("0.010"):
                    continue
                near.append((de + 4 * dp, h.row, len(h.gaps) - k <= 2))
            near = sorted(near)[:cap]
            if near:
                hit = len(c.gaps) - k <= 2
                fc.append((c, int(hit), Fr(sum(x[2] for x in near), len(near))))
                edges += [(c.row, x[1], int(hit) - int(x[2])) for x in near]
        if fc:
            res[d] = (fc, edges)
    return res


def part3(path, calls):
    print("\n== 3. Exact decimals in every comparison ==")
    ex = exact_calls(path)
    print(f"S02 eligible {len(ex)}, same rows as with floats: {[c.row for c in ex] == [c.row for c in calls]}")
    no_gal, no_og = [c for c in ex if not in_gal(c)], [c for c in ex if not in_og(c)]
    both = [c for c in no_gal if not in_og(c)]
    for cap, lab in ((3, "nearest three"), (None, "every eligible peer")):
        for sub, name in ((ex, "All"), (no_gal, "Without GAL 2013"),
                          (no_og, "Without JPN_Og 2007-08"), (both, "Without both")):
            line(exact_candidates(sub, cap), f"{name}, {lab}")
    b1 = exact_candidates(ex, tempo=True)
    line(b1, "B1 all")
    line(exact_candidates(both, tempo=True), "B1 without both")
    fl = table(R.candidates(calls, tempo=True))
    print(f"B1 forecasts added by exact decimals: {sorted(set(table(b1)) - set(fl))}, "
          f"removed: {sorted(set(fl) - set(table(b1)))}")
    old, new, told, tnew = same_forecasts(ex, "S02 exact", exact_candidates)
    og = [r for r, (c, *_) in told.items() if in_og(c)]
    up = [d for d, (_, e) in sorted(old.items()) if R.solve(e)[1] > 0]
    print(f"S02 exact Ogasawara 2007-08: {len(og)} matched, {sum(r in tnew for r in og)} left under B1; "
          f"dates with a positive minimum {len(up)}, without a B1 peer {[d for d in up if d not in new]}")


def part4(calls, name):
    """Gap before the trigger, forecast minus peer, in ms."""
    old, told = R.candidates(calls), table(R.candidates(calls))
    tnew = table(R.candidates(calls, tempo=True))
    by_row = {c.row: c for c in calls}
    for lab, inside in (("without a B1 peer", False), ("that B1 keeps", True)):
        rows = [r for r in told if (r in tnew) == inside]
        diff = [1000 * (by_row[a].gaps[by_row[a].t - 1] - by_row[b].gaps[by_row[a].t - 1])
                for _, edges in old.values() for a, b, _ in edges if (a in tnew) == inside]
        own = [told[r][0].gaps[told[r][0].t - 1] / told[r][0].pace for r in rows]
        print(f"{name} the {len(rows)} {lab}: {len(diff)} pairs with W01 peers; forecast gap longer by more "
              f"than 10 ms in {sum(x > 10 for x in diff)}, shorter by more than 10 ms in "
              f"{sum(x < -10 for x in diff)}, median {median(diff):+.1f} ms; forecast gap over its own "
              f"opening pace, median {median(own):.2f}, above 1 in {sum(x > 1 for x in own)} of {len(own)}")
    was = sum(not all(told[r][3]) for r in tnew)
    now = sum(not all(v[3]) for v in tnew.values())
    print(f"{name} kept forecasts with a peer that misses: {was} with W01 peers, {now} with B1 peers")
    near, far = [0, 0], [0, 0]
    for _, edges in R.candidates(calls, cap=None).values():
        for a, b, _ in edges:
            if a in tnew:
                f, h = by_row[a], by_row[b]
                box = near if abs(h.gaps[f.t - 1] - f.gaps[f.t - 1]) <= 0.010 else far
                box[0] += R.hit_at(h, f.t)
                box[1] += 1
    print(f"{name} every eligible peer of the kept forecasts (rows reused): within 10 ms "
          f"{near[0]}/{near[1]} hit, others {far[0]}/{far[1]}")
    change = defaultdict(float)
    for r, (c, _, e, _) in tnew.items():
        change[c.date, c.loc] += e - told[r][2]
    print(f"{name} change in expected hits on the kept forecasts by date: "
          + ", ".join(f"{d} {loc} {v:+.2f}" for (d, loc), v in sorted(change.items()) if abs(v) > 1e-9))


def main(s02, s05):
    calls = R.load_s02(s02)
    birth, _ = R.load_s05(s05, withhold=True)
    part1(calls, birth)
    part2(s02, calls)
    part3(s02, calls)
    print("\n== 4. The gap before the trigger, forecasts against W01 peers ==")
    part4(calls, "S02")
    part4(birth, "S05 withheld")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
