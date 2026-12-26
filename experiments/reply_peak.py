"""T-138 follow-up. Is the delayed reply 2.5-3.5 s after a coda timed from its last click?

Plan: experiments/reply-peak-plan.md (frozen in commit b3cbbe7). Reuses the window, rotation and
bootstrap code of reply_gap_anchor.py with the peak window. Needs xlrd==2.0.2 for the S04 sheets.
"""
import argparse
import csv
import hashlib
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reply_gap_anchor as g  # noqa: E402

g.LO, g.HI = 2.5, 3.5
first_run_windows = g.windows  # cuts the start window at e + LO; used by mistake in the first scoring


def planned_windows(s, e, m):
    """End and start windows, both cut to times after A's last click e, as the plan says."""
    lo, hi = max(s + m + g.LO, e), s + m + g.HI
    return (e + g.LO, e + g.HI), ((lo, hi) if hi > lo else None)


g.windows = planned_windows
S19A = ("dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
MAY_DAY = {"sw140": "20180520", "sw143": "20180523"}


def sha_ok(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")


def load_may(root, skip=()):
    import xlrd
    recs, dropped = defaultdict(list), []
    hashes = (Path(__file__).with_name("inputs.sha256")).read_text().splitlines()
    for line in hashes:
        sha, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = root / name
        sha_ok(path, sha)
        if path.stem in skip:
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        focal = set(sheet.col_values(1)[1:])
        if not focal <= {0, 1} or len(focal) < 2:
            dropped.append((path.stem, sheet.nrows - 1, sorted(map(str, focal))))
            continue
        for j in range(1, sheet.nrows):
            r = sheet.row_values(j)
            t = [float(x) for x in r[4:] if x != ""]
            if len(t) >= 2:
                recs[MAY_DAY[path.stem[:5]], path.stem].append((j + 1, int(r[1]), t[0], t[-1]))
    return recs, dropped


def load_103a(root):
    path = root / S19A[0]
    sha_ok(path, S19A[1])
    recs = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] != "sw103a":
                continue
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            if gaps:
                s = float(r["TsTo"])
                recs["20160412", r["REC"]].append((row, int(r["Whale"]), s, s + sum(gaps)))
    return recs


def per_rec(data, m, v2, starts_of=None):
    out = {}
    for key, val in data.items():
        st = {key: starts_of[key]} if starts_of else None
        days = g.score({key: val}, m, starts_of=st, v2=v2)
        if days:
            out[key] = days[key[0]]
    return out


def ratio(cells, i, j):
    o, e = sum(c[i] for c in cells), sum(c[j] for c in cells)
    return o / e if e else float("nan")


def stats(whole, parts):
    """P1 ratio (whole end window) and D = O/E(end-only) - O/E(start-only)."""
    w, p = list(whole.values()), list(parts.values())
    return ratio(w, 0, 1), ratio(p, 0, 1) - ratio(p, 2, 3)


def boot(whole, parts, reps=2000, seed=g.SEED):
    by_day = defaultdict(list)
    for k in whole:
        by_day[k[0]].append(k)
    rng, p1, dd = random.Random(seed), [], []
    for _ in range(reps):
        keys = [rng.choice(ks) for ks in by_day.values() for _ in ks]
        a, b = stats({i: whole[k] for i, k in enumerate(keys)}, {i: parts[k] for i, k in enumerate(keys)})
        if a == a and b == b:
            p1.append(a)
            dd.append(b)
    p1.sort()
    dd.sort()
    q = lambda x: (x[int(0.025 * len(x))], x[int(0.975 * len(x)) - 1])  # noqa: E731
    return q(p1), q(dd)


def decide(whole, parts):
    r1, d = stats(whole, parts)
    (l1, h1), (ld, hd) = boot(whole, parts)
    if r1 <= 1:
        v = "P1 fails"
    elif l1 <= 1:
        v = "inconclusive"
    elif d <= 0:
        v = "P1 supported, P2 fails"
    elif ld <= 0:
        v = "P1 supported, P2 inconclusive"
    else:
        v = "P1 and P2 supported"
    return v, r1, (l1, h1), d, (ld, hd)


def synthetic(data, m, kind, rng, p=0.3):
    out = {}
    for key, (calls, starts, t0, span) in data.items():
        new = {}
        for b, ts in starts.items():
            r = g.rotate(ts, t0, span, rng.uniform(5.0, span - 5.0))
            if kind != "null":
                for _, a, s, e in calls:
                    if a != b and rng.random() < p:
                        ref = e if kind == "end" else s + m
                        r.append(ref + rng.uniform(g.LO, g.HI))
            new[b] = sorted(t0 + (t - t0) % span for t in r)
        out[key] = new
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--sample", choices=["holdout", "may", "103a", "dev", "later", "s01", "birth"],
                    default="holdout")
    ap.add_argument("--power", type=int, default=0)
    ap.add_argument("--skip", nargs="*", default=[], help="S04 sheet stems to drop (sensitivity)")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--window", nargs=2, type=float, default=[2.5, 3.5],
                    help="seconds after the reference; other values are sensitivity checks only")
    ap.add_argument("--first-run", action="store_true",
                    help="repeat the first scoring, which cut the start window at e + 2.5 s instead of e")
    a = ap.parse_args()
    g.LO, g.HI = a.window
    if a.first_run:
        g.windows = first_run_windows

    dropped = []
    if a.sample in ("holdout", "may", "103a"):
        recs = defaultdict(list)
        if a.sample != "103a":
            may, dropped = load_may(a.root, a.skip)
            recs.update(may)
        if a.sample != "may":
            recs.update(load_103a(a.root))
    else:
        recs = g.load(a.root, a.sample)
    excl = []
    data = g.prepare(recs, excl)
    m = g.coda_median(data)
    print(f"sample {a.sample}: {len(data)} recordings, {sum(len(c) for c, *_ in data.values())} codas, "
          f"m = {m:.4f} s, {len(dropped)} sheets without two roles, {len(excl)} short or single-role")
    for x in dropped:
        print("no roles", *x)
    for x in excl:
        print("excluded", *x)

    if a.power:
        rng = random.Random(g.SEED)
        for kind in ("null", "end", "start"):
            tally = defaultdict(int)
            for _ in range(a.power):
                syn = synthetic(data, m, kind, rng)
                tally[decide(per_rec(data, m, False, syn), per_rec(data, m, True, syn))[0]] += 1
            print(f"power {kind}: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
        return

    whole, parts = per_rec(data, m, False), per_rec(data, m, True)
    v, r1, ci1, d, cid = decide(whole, parts)
    w = list(whole.values())
    print(f"P1 end window {sum(c[0] for c in w):.0f}/{sum(c[1] for c in w):.2f} = {r1:.3f} "
          f"[{ci1[0]:.3f}, {ci1[1]:.3f}]; start window (after end) "
          f"{sum(c[2] for c in w):.0f}/{sum(c[3] for c in w):.2f} = {ratio(w, 2, 3):.3f}")
    p = list(parts.values())
    print(f"P2 end-only {sum(c[0] for c in p):.0f}/{sum(c[1] for c in p):.2f}, start-only "
          f"{sum(c[2] for c in p):.0f}/{sum(c[3] for c in p):.2f}, D {d:+.3f} [{cid[0]:+.3f}, {cid[1]:+.3f}]")
    print("verdict:", v)
    for day in sorted({k[0] for k in whole}):
        wd = [whole[k] for k in whole if k[0] == day]
        pd = [parts[k] for k in parts if k[0] == day]
        print(f"date {day}: pairs {sum(c[4] for c in wd)}, end {sum(c[0] for c in wd):.0f}/{sum(c[1] for c in wd):.2f}"
              f" = {ratio(wd, 0, 1):.3f}, D {ratio(pd, 0, 1) - ratio(pd, 2, 3):+.3f}")
    for day in sorted({k[0] for k in whole}):
        rest = [whole[k] for k in whole if k[0] != day]
        if rest:
            print(f"without {day}: end {sum(c[0] for c in rest):.0f}/{sum(c[1] for c in rest):.2f}"
                  f" = {ratio(rest, 0, 1):.3f}")
    if a.details:
        for k in sorted(whole):
            c, q = whole[k], parts[k]
            print("rec", *k, f"pairs {c[4]} end {c[0]:.0f}/{c[1]:.2f} end-only {q[0]:.0f}/{q[1]:.2f} "
                  f"start-only {q[2]:.0f}/{q[3]:.2f}")


if __name__ == "__main__":
    main()
