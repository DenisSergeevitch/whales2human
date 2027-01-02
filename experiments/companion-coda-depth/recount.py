"""Independent recount of experiments/companion-coda-depth/plan.md.

Shares no scoring function with score.py.

  python3 -I experiments/companion-coda-depth/recount.py S19A_CSV S06_DIR
"""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

PAIRS = (
    ("sw14_119a", "sw14_119b", -1870.161, "2014-04-29"),
    ("sw15_078a", "sw15_078c", -2466.838, "2015-03-19"),
    ("sw15_090a", "sw15_090b", -1449.715, "2015-03-31"),
    ("sw15_091a", "sw15_091b", -2000.202, "2015-04-01"),
)
ALIAS = {
    "sw119a": "sw14_119a", "sw119b": "sw14_119b", "sw078a": "sw15_078a",
    "sw078c": "sw15_078c", "sw090a": "sw15_090a", "sw090b": "sw15_090b",
    "sw091a": "sw15_091a", "sw091b": "sw15_091b",
}
ON = {
    "sw14_119a": 697.0, "sw14_119b": 0.0, "sw15_078a": 0.0, "sw15_078c": 0.0,
    "sw15_090a": 0.0, "sw15_090b": 0.0, "sw15_091a": 0.0, "sw15_091b": 5373.0,
}
OFF = {
    "sw14_119a": 33363.0, "sw14_119b": 31572.0, "sw15_078a": 35538.0, "sw15_078c": 36143.0,
    "sw15_090a": 36851.0, "sw15_090b": 32423.0, "sw15_091a": 31504.0, "sw15_091b": 29500.0,
}


def sha(path):
    h = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    assert h in Path(ROOT / "experiments" / "inputs.sha256").read_text().split()
    return h


def read_table(path):
    bag = {t: [] for pair in PAIRS for t in pair[:2]}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            tag = ALIAS.get(row["Tag"])
            if tag is None:
                continue
            n = int(float(row["nClicks"]))
            gaps = []
            good = n >= 2
            for k in range(1, n):
                g = float(row["ICI%d" % k])
                gaps.append(g)
                if g <= 0:
                    good = False
            if not good:
                continue
            start = float(row["TsTo"])
            try:
                dur = float(row["Duration"])
            except ValueError:
                dur = float("nan")
            end = start + dur if math.isfinite(dur) and dur > 0 else start + sum(gaps)
            foc = str(row["Focal"]).strip() in ("1", "1.0")
            bag[tag].append((start, end, n, tuple(gaps), foc))
    for tag in bag:
        bag[tag].sort()
    return bag


def clock(a_rows, b_rows):
    diffs = []
    index = {}
    for sb, eb, nb, gb, fb in b_rows:
        if nb >= 3:
            index.setdefault(nb, []).append((sb, gb))
    for sa, ea, na, ga, fa in a_rows:
        if na < 3:
            continue
        for sb, gb in index.get(na, []):
            if max(abs(x - y) for x, y in zip(ga, gb)) <= 0.002:
                diffs.append(sb - sa)
    arr = np.array(diffs)
    mode = np.round(arr)
    keys, cnt = np.unique(mode, return_counts=True)
    m = keys[np.argmax(cnt)]
    keep = arr[np.abs(arr - m) <= 2]
    return float(np.median(keep)), int(keep.size)


def pressure(folder, tag):
    path = Path(folder) / (tag + "prh10.mat")
    sha(path)
    rec = s06.loadmat(str(path), variable_names=["p", "fs"])
    fs = int(np.ravel(rec["fs"])[0])
    p = np.asarray(rec["p"], float).ravel()
    return p, fs


def depth_at(p, fs, t):
    i = int(round(t * fs))
    return float(p[i]) if 0 <= i < len(p) else float("nan")


def worn(tag, t):
    return ON[tag] <= t < OFF[tag]


def covered(tag, t0, t1, n, fs):
    if t0 < 0 or int(round(t1 * fs)) >= n:
        return False
    if tag == "sw15_091a" and not (t1 < 6420.0 or t0 > 6450.0):
        return False
    if tag == "sw15_078c" and t1 > 16346.0:
        return False
    return True


def finite_span(p, fs, t0, t1):
    vals = [depth_at(p, fs, t0), depth_at(p, fs, t1)]
    sec = math.ceil(t0)
    while sec <= math.floor(t1):
        vals.append(depth_at(p, fs, float(sec)))
        sec += 1
    return all(math.isfinite(v) for v in vals)


def signed_towards(p, fs, t, caller_depth, horizon=60.0):
    d0 = depth_at(p, fs, t)
    d1 = depth_at(p, fs, t + horizon)
    if not all(math.isfinite(x) for x in (d0, d1, caller_depth)):
        return float("nan")
    delta = caller_depth - d0
    if delta == 0:
        return 0.0
    return (1.0 if delta > 0 else -1.0) * (d1 - d0)


def overlap(caller, listener, nC, nL, fsC, fsL, shift):
    start = max(ON[caller], ON[listener] - shift, 0.0)
    end = min(OFF[caller], OFF[listener] - shift, (nC - 1) / fsC, (nL - 1) / fsL - shift)
    if caller == "sw15_078c":
        end = min(end, 16346.0)
    if listener == "sw15_078c":
        end = min(end, 16346.0 - shift)
    return start, end


def any_near(starts, t0, t1):
    return any(t0 <= s <= t1 for s in starts)


def grid_moments(pC, fsC, nC, pL, fsL, nL, caller, listener, shift, ov0, ov1, focL):
    t = math.ceil((ov0 + 90.0) / 10.0) * 10.0
    rows = []
    while t <= ov1 - 60.0 + 1e-9:
        tl = t + shift
        item = None
        if worn(caller, t) and worn(listener, tl):
            if covered(caller, t - 90.0, t + 60.0, nC, fsC) and covered(listener, tl - 90.0, tl + 60.0, nL, fsL):
                if finite_span(pC, fsC, t - 30.0, t + 60.0) and finite_span(pL, fsL, tl - 30.0, tl + 60.0):
                    dC = depth_at(pC, fsC, t)
                    dL = depth_at(pL, fsL, tl)
                    v = (dL - depth_at(pL, fsL, tl - 20.0)) / 20.0
                    tw = signed_towards(pL, fsL, tl, dC)
                    if (dC >= 5.0 and dL >= 5.0 and abs(dL - dC) >= 10.0 and
                            math.isfinite(v) and math.isfinite(tw)):
                        item = dict(tC=t, tL=tl, dC=dC, dL=dL, gap=abs(dL - dC), v=v, tw=tw,
                                    nearL=any_near(focL, tl - 60.0, tl + 60.0))
        rows.append(item)
        t += 10.0
    return rows


def run_dir(table, press, grids, caller, listener, shift, date, moved=None):
    rowsC = table[caller]
    rowsL = table[listener]
    focL = [r[0] for r in rowsL if r[4]]
    focC = [r for r in rowsC if r[4]]
    events = focC if moved is None else moved
    startsC = [r[0] for r in events]
    pC, fsC = press[caller]
    pL, fsL = press[listener]
    grid = grids[(caller, listener)]
    counts = dict(focal=0, double=0, wear=0, cover=0, depthnan=0, shallow=0, gap=0, controls=0, scored=0)
    kept = []
    for start, end, n, gaps, foc in events:
        counts["focal"] += 1
        mapped = start + shift
        hit = False
        for ls, le, ln, lg, lf in rowsL:
            if lf and ln == n and max(abs(x - y) for x, y in zip(gaps, lg)) <= 0.002 and abs(ls - mapped) <= 2.0:
                hit = True
                break
        if hit:
            counts["double"] += 1
            continue
        tC, tL = end, end + shift
        if not (worn(caller, tC) and worn(listener, tL)):
            counts["wear"] += 1
            continue
        if not (covered(caller, tC - 90.0, tC + 60.0, len(pC), fsC) and
                covered(listener, tL - 90.0, tL + 60.0, len(pL), fsL)):
            counts["cover"] += 1
            continue
        if not (finite_span(pC, fsC, tC - 30.0, tC + 60.0) and finite_span(pL, fsL, tL - 30.0, tL + 60.0)):
            counts["depthnan"] += 1
            continue
        dC = depth_at(pC, fsC, tC)
        dL = depth_at(pL, fsL, tL)
        if dC < 5.0 or dL < 5.0:
            counts["shallow"] += 1
            continue
        gap = abs(dL - dC)
        if gap < 10.0:
            counts["gap"] += 1
            continue
        v0 = (dL - depth_at(pL, fsL, tL - 20.0)) / 20.0
        ctr = []
        for item in grid:
            if item is None or item["nearL"]:
                continue
            if abs(item["tL"] - tL) <= 40.0:
                continue
            if abs(item["dL"] - dL) > 20.0 or abs(item["gap"] - gap) > 20.0:
                continue
            if not math.isfinite(v0) or abs(item["v"] - v0) > 0.10:
                continue
            if any_near(startsC, item["tC"] - 60.0, item["tC"] + 60.0):
                continue
            ctr.append(item["tw"])
        if len(ctr) < 8:
            counts["controls"] += 1
            continue
        tw = signed_towards(pL, fsL, tL, dC)
        d_before = depth_at(pL, fsL, tL - 60.0)
        if dC == d_before:
            pb = 0.0
        else:
            pb = (1.0 if dC - d_before > 0 else -1.0) * (dL - d_before)
        counts["scored"] += 1
        mean_c = sum(ctr) / len(ctr)
        kept.append(dict(date=date, excess=tw - mean_c, gap=gap,
                         placebo=pb - mean_c, tC=tC, caller=caller, listener=listener,
                         towards=tw, nctrl=len(ctr)))
    return kept, counts


def date_stat(rows, key="excess"):
    by = {}
    for r in rows:
        by.setdefault(r["date"], []).append(r[key])
    means = {d: sum(v) / len(v) for d, v in by.items()}
    if not means:
        return float("nan"), means
    return sum(means.values()) / len(means), means


def main():
    csv_path, folder = sys.argv[1], sys.argv[2]
    sha(csv_path)
    table = read_table(csv_path)
    press = {tag: pressure(folder, tag) for pair in PAIRS for tag in pair[:2]}
    clocks = {}
    print("clocks", flush=True)
    for a, b, pub, date in PAIRS:
        est, n = clock(table[a], table[b])
        print("  %s %s->%s: estimated %+.3f from %d matches, published %+.3f" % (date, a, b, est, n, pub), flush=True)
        assert abs(est - pub) <= 0.1
        clocks[(a, b)] = est
    grids = {}
    for a, b, _, date in PAIRS:
        off = clocks[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            pC, fsC = press[caller]
            pL, fsL = press[listener]
            ov0, ov1 = overlap(caller, listener, len(pC), len(pL), fsC, fsL, shift)
            focL = [r[0] for r in table[listener] if r[4]]
            grids[(caller, listener)] = grid_moments(
                pC, fsC, len(pC), pL, fsL, len(pL), caller, listener, shift, ov0, ov1, focL
            )
    scored = []
    print("eligibility", flush=True)
    for a, b, _, date in PAIRS:
        off = clocks[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            rows, counts = run_dir(table, press, grids, caller, listener, shift, date)
            scored.extend(rows)
            print("  %s %s->%s: focal=%d double=%d wear=%d cover=%d depthnan=%d shallow=%d gap=%d controls=%d scored=%d" %
                  (date, caller, listener, counts["focal"], counts["double"], counts["wear"],
                   counts["cover"], counts["depthnan"], counts["shallow"], counts["gap"],
                   counts["controls"], counts["scored"]), flush=True)
    stat, means = date_stat(scored)
    n = len(scored)
    wide = sum(1 for r in scored if r["gap"] >= 20.0)
    floor = n >= 20 and len(means) >= 3 and wide >= 10
    print("scored cues %d dates %d gap>=20 %d floor %s" % (n, len(means), wide, "met" if floor else "missed"), flush=True)
    for d in sorted(means):
        nd = sum(1 for r in scored if r["date"] == d)
        print("  date %s: n=%d mean excess %+.3f m" % (d, nd, means[d]), flush=True)
    print("primary %+.3f m" % stat, flush=True)
    if scored:
        plac, _ = date_stat(scored, "placebo")
        print("placebo date-mean excess %+.3f m" % plac, flush=True)
        print("cues", flush=True)
        for r in scored:
            print("  %s %s->%s tC=%.3f gap=%.2f towards=%+.2f excess=%+.2f nctrl=%d" %
                  (r["date"], r["caller"], r["listener"], r["tC"], r["gap"], r["towards"], r["excess"], r["nctrl"]), flush=True)
    rng = np.random.default_rng(20261226)
    ge = 0
    obs = stat if math.isfinite(stat) else -1e99
    for i in range(999):
        moved_rows = []
        for a, b, _, date in PAIRS:
            off = clocks[(a, b)]
            for caller, listener, shift in ((a, b, off), (b, a, -off)):
                pC, fsC = press[caller]
                pL, fsL = press[listener]
                ov0, ov1 = overlap(caller, listener, len(pC), len(pL), fsC, fsL, shift)
                foc = [r for r in table[caller] if r[4]]
                length = ov1 - ov0
                delta = float(rng.uniform(0.0, length)) if length > 0 else 0.0
                moved = []
                for s, e, nclk, gaps, f in foc:
                    ns = ov0 + ((s - ov0 + delta) % length) if length > 0 else s
                    moved.append((ns, ns + (e - s), nclk, gaps, True))
                rows, _ = run_dir(table, press, grids, caller, listener, shift, date, moved=moved)
                moved_rows.extend(rows)
        s, _ = date_stat(moved_rows)
        val = s if math.isfinite(s) else -1e99
        if val >= obs:
            ge += 1
        if (i + 1) % 50 == 0:
            print("  shifts %d/999" % (i + 1), flush=True)
    p = (1 + ge) / 1000.0
    print("shift p %.4f (%d of 999 at least as large)" % (p, ge), flush=True)
    if not floor:
        verd = "inconclusive"
    else:
        dates_pos = sum(1 for v in means.values() if v > 0)
        counts = {}
        for r in scored:
            counts[r["date"]] = counts.get(r["date"], 0) + 1
        top = max(counts, key=counts.get)
        rest = [r for r in scored if r["date"] != top]
        stat_wo, _ = date_stat(rest)
        plac, _ = date_stat(scored, "placebo")
        loo = []
        for d in means:
            s2, _ = date_stat([r for r in scored if r["date"] != d])
            loo.append(s2)
        if stat > 0 and p <= 0.05 and dates_pos >= 3 and stat_wo > 0 and plac < stat:
            verd = "exploratory support"
        elif stat <= 0 or (loo and max(loo) < 5.0):
            verd = "failed"
        else:
            verd = "inconclusive"
    print("VERDICT: %s" % verd, flush=True)


if __name__ == "__main__":
    main()
