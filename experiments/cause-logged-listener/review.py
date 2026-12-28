"""POST HOC, written 26 December 2026 after an independent review. No verdict depends on it; plan.md and score.py are unchanged.

    python3 -I experiments/cause-logged-listener/review.py S19A_CSV S06_DIR

A. The plan's rules on the other same-day S19A tag pairs, which the plan did not name.
B. The calls without a copy on the four planned pairs: listener's record, depth and silent stretches.
   Times on the whale come from experiments/behaviour-labels/deployments.csv.
C. The 80 calls lost to the 5 m gate, and other gates.
D. Chance copies at the eligible calls.
E. How the 42 strict non-matches differ from the row beside them.
F. overlapB without codas the listener starts after the call, and what the raw response difference consists of.
G. The strict contrast with both directions of an exchange resampled together.
H. Double credits and eligible calls by date.
I. Added after a second review: calls without a copy with both whales deep, by one definition on all ten same-day pairs.
It reuses the loader, the matcher and build() of score.py, so it is not an independent recount.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

PLANNED = list(score.PAIRS)
C_078BC = -1242.62  # experiments/coda_1146.py, sw15_078 b/c


def hms(t):
    h, m, s = (int(x) for x in t.split(":"))
    return 3600 * h + 60 * m + s


def tag_on(csv_path):
    with open(csv_path, newline="", encoding="utf-8-sig") as fh:
        return {r["Tag"]: r["TagOnTime"] for r in csv.DictReader(fh)}


def depth(s06dir, tag):
    """score.depth_series for 10 Hz files; the one 12.5 Hz file (sw16_133b) is read at 10 Hz steps."""
    if (Path(s06dir) / f"{tag}prh10.mat").exists():
        return score.depth_series(s06dir, tag)
    path = Path(s06dir) / f"{tag}prh13.mat"
    score.check_hash(path)
    m = score.s06.loadmat(str(path), variable_names=["p", "fs"])
    fs, p = float(np.ravel(m["fs"])[0]), np.asarray(m["p"], float).ravel()
    t = np.arange(int(len(p) / fs * score.FS)) / score.FS
    return p[np.minimum(np.round(t * fs).astype(int), len(p) - 1)]


def silent(starts, t):
    """Length of the stretch without any listed coda that holds t (infinite outside the first to last row)."""
    before, after = starts[starts <= t], starts[starts >= t]
    return float(after[0] - before[-1]) if len(before) and len(after) else float("inf")


def span(v):
    return f"{min(v):.0f} to {max(v):.0f}" if len(v) else "-"


def walk(rows, dep, pairs):
    """Every wearer coda with the first step it fails, as in score.build."""
    out = []
    for a, b, off, date in pairs:
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            cX, cY = rows[X], rows[Y]
            own, other = [d for d in cY if d["focal"]], [d for d in cY if not d["focal"]]
            sX, sY = np.array([c["s"] for c in cX]), np.array([d["s"] for d in cY])
            bout, last = 0, -1e9
            for c in cX:
                if not c["focal"]:
                    continue
                s, arr, end = c["s"], c["s"] + conv, c["e"] + conv
                bout += s - last > score.BOUT_GAP
                last = s
                dX, dY = score.at(dep[X], s), score.at(dep[Y], arr)
                if any(score.same_call(c, d) and abs(d["s"] - arr) <= 2 for d in own):
                    why = "double"
                elif arr < sY[0] or arr > sY[-1]:
                    why = "outside record"
                elif not (sY[0] <= arr - 60 and sY[-1] >= arr + 30):
                    why = "listener margin"
                elif not (sX[0] <= s - 60 and sX[-1] >= s + 30):
                    why = "caller margin"
                elif not (dX >= score.DEPTH_GATE and dY >= score.DEPTH_GATE):
                    why = "shallow"
                else:
                    why = "eligible"
                out.append(dict(date=date, X=X, Y=Y, c=c, arr=arr, dX=dX, dY=dY, why=why, other=other, bout=(X, bout),
                                t=s if X == a else arr, off=len(dep[Y]) / score.FS,
                                clean=int(any(d["s"] <= end and d["e"] >= arr - 1 for d in own)),
                                copy=any(abs(d["s"] - arr) <= score.COPY_WIN for d in other),
                                near=float(np.min(np.abs(sY - arr))), silent=silent(sY, arr)))
    return out


def part_a(rows, dep, extra):
    print("A. The plan's rules on the other same-day S19A pairs")
    print("  pair                   clock, s                       exact shared codas on it   direction eligible logged not logged")
    total, keep = Counter(), []
    for a, b, off, date, how in extra:
        shared = sum(score.same_call(c, d) and c["n"] >= 3 and abs(d["s"] - c["s"] - off) <= 1 for c in rows[a] for d in rows[b])
        score.PAIRS = [(a, b, off, date)]
        got = score.build(rows, dep)
        for X, Y, conv in ((a, b, off), (b, a, -off)):
            g = [r for r in got if r["dirn"] == f"{X}->{Y}"]
            n1 = sum(r["L"] for r in g)
            total["n"] += len(g)
            total["L"] += n1
            print(f"  {a}/{b[5:]} {off:11.3f} {how:32s} {shared:3d}   {X[5:]}->{Y[5:]} {len(g):4d} {n1:4d} {len(g) - n1:4d}")
            if len(g) > n1:
                w = [r for r in walk(rows, dep, score.PAIRS) if r["why"] == "eligible" and r["X"] == X and not r["copy"]]
                keep += [r for r in g if not r["L"]]
                print(f"      not logged: {len({r['bout'] for r in g if not r['L']})} bout, listener at {span([r['depthB'] for r in g])} m, "
                      f"depth gap {span([r['gap'] for r in g])} m, silent stretch of the listener's table {span([r['silent'] for r in w])} s, "
                      f"nearest listed coda {span([r['near'] for r in w])} s away")
                if how.startswith("written"):
                    for h in (-3600, 3600):
                        score.PAIRS = [(a, b, off + h, date)]
                        z = [r for r in score.build(rows, dep) if r["dirn"] == f"{X}->{Y}"]
                        print(f"      clock moved by {h:+d} s: eligible {len(z)}, logged {sum(r['L'] for r in z)}")
    score.PAIRS = PLANNED
    print(f"  total: eligible {total['n']}, logged {total['L']}, not logged {total['n'] - total['L']}")
    main_rows = score.build(rows, dep)
    print(f"  depth gap, m, median: {np.median([r['gap'] for r in main_rows]):.2f} for the {len(main_rows)} planned eligible calls, "
          f"{np.median([r['gap'] for r in keep]):.0f} for these {len(keep)} not logged; "
          f"SMD if pooled {score.smd(main_rows + keep, 'gap'):+.1f}")
    print(f"  Listener's own coda within 10 s after these {len(keep)}: {sum(r['y'] for r in keep)} (not interpreted)")


def part_b(w):
    with open(score.ROOT / "experiments" / "behaviour-labels" / "deployments.csv", newline="") as fh:
        on = {r["tag"]: float(r["on_whale_s"]) for r in csv.DictReader(fh)}
    print("\nB. Calls without a copy on the four planned pairs, not credited to both wearers")
    miss = [r for r in w if r["why"] != "double" and not r["copy"]]
    print(f"  all {len(miss)}: {dict(Counter(r['why'] for r in miss))}")
    print("  where the listener was               outside record  listener margin  caller margin  shallow gate")
    steps = ("outside record", "listener margin", "caller margin", "shallow")
    states = (("no tag yet, before its record starts", lambda r: r["arr"] < 0),
              ("tag not yet on its whale (labels)", lambda r: 0 <= r["arr"] < on[r["Y"]]),
              ("tag off the whale again", lambda r: r["arr"] >= r["off"]),
              ("shallower than 2 m", lambda r: r["arr"] >= on[r["Y"]] and r["dY"] < 2),
              ("2 to 200 m", lambda r: 2 <= r["dY"] < 200),
              ("200 m or deeper", lambda r: r["dY"] >= 200))
    for name, f in states:
        print(f"  {name:36s} " + " ".join(f"{sum(f(r) and r['why'] == s for r in miss):14d}" for s in steps))
    deep = [r for r in miss if r["dX"] >= 5 and r["dY"] >= 5]
    print(f"  both whales at 5 m or deeper: {len(deep)}, all outside the listener's record: {all(r['why'] == 'outside record' for r in deep)}; "
          f"{len({r['bout'] for r in deep})} bouts, by listener {dict(Counter(r['Y'] for r in deep))}")
    print(f"    listener at {span([r['dY'] for r in deep])} m, depth gap {span([abs(r['dX'] - r['dY']) for r in deep])} m, "
          f"nearest listed coda {span([r['near'] for r in deep])} s away")
    sh = [r for r in miss if r["why"] == "shallow"]
    print(f"  the {len(sh)} lost to the 5 m gate, by the silent stretch of the listener's table around the call")
    for (tag, gap), n in sorted(Counter((r["Y"], round(r["silent"])) for r in sh).items()):
        print(f"    {tag}: {n:3d} calls in a stretch of {gap} s")
    print(f"    longer than 600 s: {sum(r['silent'] > 600 for r in sh)} of {len(sh)}")


def part_c(w):
    print("\nC. The calls lost to the 5 m gate")
    g = [r for r in w if r["why"] == "shallow"]
    for name, f in (("both whales shallower than 5 m", lambda r: r["dX"] < 5 and r["dY"] < 5),
                    ("only the listener shallower", lambda r: r["dX"] >= 5 and r["dY"] < 5),
                    ("only the caller shallower", lambda r: r["dX"] < 5 and r["dY"] >= 5)):
        k = [r for r in g if f(r)]
        print(f"  {name:32s} {len(k):3d}, copy {sum(r['copy'] for r in k):3d}, no copy {sum(not r['copy'] for r in k):3d}")
    no = [r for r in g if not r["copy"]]
    print(f"  without a copy: listener no deeper than {max(r['dY'] for r in no):.2f} m, caller down to {max(r['dX'] for r in no):.1f} m")
    pool = [r for r in w if r["why"] in ("shallow", "eligible")]
    for gate in (1, 1.5, 2, 3, 5, 10):
        k = [r for r in pool if r["dX"] >= gate and r["dY"] >= gate]
        print(f"  both at {gate:>4} m or deeper: {sum(r['copy'] for r in k)} of {len(k)} have a copy")


def part_d(w):
    print("\nD. Any other-voice row within 1 s of the arrival moved by +-30, +-60, +-90 s")
    for name, k in (("all wearer codas", w), ("eligible calls", [r for r in w if r["why"] == "eligible"])):
        v = [np.mean([any(abs(d["s"] - r["arr"] - q) <= 1 for d in r["other"]) for q in (-90, -60, -30, 30, 60, 90)]) for r in k]
        print(f"  {name:18s} n {len(k):3d}  {100 * np.mean(v):.1f}%")


def part_e(w):
    print("\nE. The 42 eligible calls without a strict copy")
    off, kinds, clicks, fit, worst = Counter(), Counter(), 0, 0, []
    for r in w:
        if r["why"] != "eligible":
            continue
        c = r["c"]
        near = [d for d in r["other"] if abs(d["s"] - r["arr"]) <= 1]
        if any(score.same_call(c, d) for d in near):
            continue
        t = np.r_[0, np.cumsum(c["ici"])]
        best = None
        for d in near:
            u = np.r_[0, np.cumsum(d["ici"])]
            for i in range(len(t)):  # line up any click of one row with any click of the other
                for j in range(len(u)):
                    hit = int(np.sum(np.min(np.abs((t - t[i])[:, None] - (u - u[j])[None]), 1) <= .02))
                    same = d["n"] == c["n"]
                    if best is None or (hit, same) > best[:2]:
                        best = (hit, same, d)
        d = best[2]
        kinds["same click count" if d["n"] == c["n"] else "more clicks" if d["n"] > c["n"] else "fewer clicks"] += 1
        if d["n"] == c["n"]:
            off[sum(abs(x - y) > .002 for x, y in zip(c["ici"], d["ici"]))] += 1
        shorter = min(len(t), d["n"])
        clicks, fit = clicks + shorter, fit + min(best[0], shorter)
        worst.append(shorter - min(best[0], shorter))
    print(f"  {sum(kinds.values())} calls: {dict(kinds)}")
    print(f"  same click count, number of intervals off by more than 2 ms: {dict(sorted(off.items()))}")
    print(f"  clicks of the shorter row that line up within 20 ms: {fit} of {clicks}; calls with every one: {sum(x == 0 for x in worst)}, "
          f"with one short: {sum(x == 1 for x in worst)}, more: {sum(x > 1 for x in worst)}")


def part_f(rows, dep, w):
    print("\nF. Strict exposure and the listener's own calling")
    data = score.build(rows, dep, strict=True)
    same = [r for r in w if r["why"] == "eligible"]  # walk() and score.build() go through the calls in one order
    assert len(same) == len(data) and all(r["depthB"] == z["dY"] and r["nclicks"] == z["c"]["n"] for r, z in zip(data, same))
    for r, z in zip(data, same):
        r["clean"], r["t"] = z["clean"], z["t"]
    for name in ("overlapB", "clean"):
        print(f"  {'planned flag (counts codas started up to 1 s after the call)' if name == 'overlapB' else 'flag limited to codas started by the end of the call'}")
        print(f"    flagged {sum(r[name] for r in data)} of {len(data)}, SMD {score.smd(data, name):+.3f}")
        for v in (0, 1):
            g1, g0 = ([r["y"] for r in data if r["L"] == L and r[name] == v] for L in (1, 0))
            print(f"    flag {v}: logged {sum(g1)}/{len(g1)}, not {sum(g0)}/{len(g0)}")
        mix = rate = 0.0
        for v in (0, 1):
            p, q = [], []
            for L in (1, 0):
                g = [r for r in data if r["L"] == L]
                k = [r["y"] for r in g if r[name] == v]
                p.append(len(k) / len(g))
                q.append(np.mean(k))
            mix += (p[0] - p[1]) * (q[0] + q[1]) / 2
            rate += (q[0] - q[1]) * (p[0] + p[1]) / 2
        raw = score.diff(data, "y")
        print(f"    raw difference {raw:+.3f} = {mix:+.3f} from a different share of flagged calls ({100 * mix / raw:.0f}%) {rate:+.3f} within flag classes")
    only = [r for r in data if r["overlapB"] and not r["clean"]]
    print(f"  flagged only by a coda started after the call: {len(only)} ({sum(r['L'] for r in only)} logged), of which followed by a listener coda within 10 s: {sum(r['y'] for r in only)}")
    print(f"  adjusted difference of the plan (all eight covariates): {score.adjusted(data):+.3f}, {100 * score.adjusted(data) / score.diff(data, 'y'):.0f}% of the raw one")
    return data


def part_g(rows, data):
    print("\nG. Strict exposure, both directions of an exchange resampled together (gaps of 60 s or less on one clock)")
    group = {}
    for a, b, off, date in PLANNED:
        t = np.sort([c["s"] for c in rows[a] if c["focal"]] + [d["s"] - off for d in rows[b] if d["focal"]])
        group[date] = (t, np.r_[0, np.cumsum(np.diff(t) > score.BOUT_GAP)])
    by = defaultdict(lambda: defaultdict(list))
    for r in data:
        t, g = group[r["date"]]
        by[r["date"]][int(g[np.argmin(np.abs(t - r["t"]))])].append(r)
    print(f"  bouts by direction {len({r['bout'] for r in data})}, joined exchanges {sum(len(v) for v in by.values())}, by date { {k: len(v) for k, v in by.items()} }")
    rng = np.random.default_rng(score.SEED)
    out = defaultdict(list)
    for _ in range(score.NBOOT):
        samp = []
        for cell in by.values():
            keys = list(cell)
            for k in rng.integers(0, len(keys), len(keys)):
                samp += cell[keys[k]]
        for name, v in (("gap SMD", score.smd(samp, "gap")), ("placebo difference", score.diff(samp, "placebo")), ("raw response difference", score.diff(samp, "y"))):
            out[name].append(v)
    obs = {"gap SMD": score.smd(data, "gap"), "placebo difference": score.diff(data, "placebo"), "raw response difference": score.diff(data, "y")}
    for name, v in out.items():
        lo, hi = np.nanpercentile(v, [2.5, 97.5])
        print(f"  {name:24s} {obs[name]:+.3f}  [{lo:+.3f}, {hi:+.3f}]")


def part_h(w):
    print("\nH. Wearer codas by date")
    for _, _, _, date in PLANNED:
        k = [r for r in w if r["date"] == date]
        print(f"  {date}: {len(k)}, credited to both wearers {sum(r['why'] == 'double' for r in k)}, eligible {sum(r['why'] == 'eligible' for r in k)}")
    n = sum(r["why"] == "double" for r in w)
    print(f"  {n} double credits are {n // 2} calls counted from both sides")


def part_i(rows, dep, pairs):
    print("\nI. One definition on all ten same-day pairs: a wearer coda not credited to both wearers, no other-voice row within 1 s")
    print("   on the listener's tag, both whales at 5 m or deeper, at any eligibility step. A call counts once per listener's tag.")
    print("  caller -> listener       calls  no copy  bouts   under 100 m  100 to 300 m  300 m or more   listener, m    nearest row, s   by step")
    pool, after = [], Counter()
    for p in pairs:
        every = [r for r in walk(rows, dep, [p[:4]]) if r["why"] != "double"]
        after.update(f"{r['X']} -> {r['Y']}" for r in every if not r["copy"] and (r["c"]["s"] >= len(dep[r["X"]]) / score.FS or r["arr"] >= r["off"]))
        w = [r for r in every if r["dX"] >= score.DEPTH_GATE and r["dY"] >= score.DEPTH_GATE]
        for X, Y in ((p[0], p[1]), (p[1], p[0])):
            k = [r for r in w if r["X"] == X]
            g = [r for r in k if not r["copy"]]
            pool += g
            if not g:
                print(f"  {X} -> {Y}  {len(k):4d}  {0:6d}")
                continue
            d = np.array([abs(r["dX"] - r["dY"]) for r in g])
            print(f"  {X} -> {Y}  {len(k):4d}  {len(g):6d}  {len({r['bout'] for r in g}):5d}  {np.sum(d < 100):10d}  {np.sum((d >= 100) & (d < 300)):11d}  {np.sum(d >= 300):12d}   "
                  f"{span([r['dY'] for r in g]):>12s}  {span([r['near'] for r in g]):>15s}   {dict(Counter(r['why'] for r in g))}")
    d = np.array([abs(r["dX"] - r["dY"]) for r in pool])
    four = {q for p in PLANNED for q in [(p[0], p[1]), (p[1], p[0])]}
    mine = np.array([(r["X"], r["Y"]) in four for r in pool])
    for name, m in (("four planned pairs", mine), ("six other pairs", ~mine), ("all ten", mine | True)):
        print(f"  {name:20s} {m.sum():4d} calls: under 100 m apart in depth {np.sum(m & (d < 100))}, 100 to 300 m {np.sum(m & (d >= 100) & (d < 300))}, 300 m or more {np.sum(m & (d >= 300))}")
    print(f"  {len({(r['X'], r['c']['s']) for r in pool})} different calls, {len({(r['X'], r['Y'], r['bout']) for r in pool})} bouts by direction")
    print(f"  with a listed coda on the listener's tag within 60 s: {sum(r['near'] <= 60 for r in pool)}, within 600 s: {sum(r['near'] <= 600 for r in pool)}")
    print(f"  not counted, because one of the two tags had come off its whale (tools/s06.py): {dict(after)}")
    print("  The calls under 100 m apart in depth, by bout")
    by = defaultdict(list)
    for r, x in zip(pool, d):
        if x < 100:
            by[(r["X"], r["Y"], r["bout"])].append((r, x))
    for (X, Y, _), v in by.items():
        print(f"    {X} -> {Y}: {len(v)} calls, listener at {span([r['dY'] for r, _ in v])} m, caller at {span([r['dX'] for r, _ in v])} m, depth gap {span([x for _, x in v])} m, "
              f"nearest listed coda {min(r['near'] for r, _ in v):.1f} to {max(r['near'] for r, _ in v):.1f} s away, step {dict(Counter(r['why'] for r, _ in v))}")


def main():
    csv_path, s06dir = sys.argv[1:3]
    score.check_hash(csv_path)
    on = tag_on(csv_path)
    nominal = {k: float(hms(on[f"sw{k}a"]) - hms(on[f"sw{k}b"])) for k in ("106", "114", "100")}
    extra = [("sw14_106a", "sw14_106b", nominal["106"], "2014-04-16", "written tag-on times"),
             ("sw14_114a", "sw14_114b", nominal["114"], "2014-04-24", "written tag-on times"),
             ("sw15_078a", "sw15_078b", PLANNED[1][2] - C_078BC, "2015-03-19", "through sw15_078c"),
             ("sw15_078b", "sw15_078c", C_078BC, "2015-03-19", "shared codas"),
             ("sw15_100a", "sw15_100b", nominal["100"], "2015-04-10", "written tag-on times")]
    score.PAIRS = PLANNED + [e[:4] for e in extra] + [("sw16_133a", "sw16_133b", 0.0, "2016-05-12")]
    rows = score.load(csv_path)
    extra.append(("sw16_133a", "sw16_133b", score.est_offset(rows["sw16_133a"], rows["sw16_133b"]), "2016-05-12", "shared codas, estimated here"))
    score.PAIRS = PLANNED
    dep = {t: depth(s06dir, t) for p in PLANNED + extra for t in p[:2]}
    part_a(rows, dep, extra)
    w = walk(rows, dep, PLANNED)
    part_b(w)
    part_c(w)
    part_d(w)
    part_e(w)
    data = part_f(rows, dep, w)
    part_g(rows, data)
    part_h(w)
    part_i(rows, dep, PLANNED + extra)


if __name__ == "__main__":
    main()
