"""Does a caller's coda vowel predict the other tagged whale's next vertical move?

Frozen plan: experiments/vowel-move-plan.md. Reads S19A (Assayag et al.
retagged table), S58B (Beguš et al. codamd.csv, codasp.csv), S01
DominicaCodas.csv (dates only) and S06 (Jacobs et al. prh10.mat). Run with
    python -I experiments/vowel_move.py "$D" [--auto] [--details] [--rounded]

Sensor indexes are the last sample at or before the prediction time on each
tag's own clock (floor). `--rounded` reproduces the earlier published version,
which rounded to the nearest sample and so could read one sample after t0.
"""
import argparse
import csv
import hashlib
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TIMES = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
HASH = {
    TIMES: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    # S06 Mendeley v2 files not yet in inputs.sha256 (hashes as published by Mendeley)
    "S06/sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "S06/sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "S06/sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "S06/sw16_133bprh13.mat": "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
}
YEAR = {"2014": "14", "2015": "15", "2016": "16"}
TOL = 0.002          # 2 ms gap tolerance for "same coda on two tags"
HIST = 30.0          # history window (s)
HORIZON = 10.0       # primary outcome horizon (s)
PITCH_H = 5.0        # secondary outcome horizon (s)
RIDGE = 1.0
EPS = 1e-9           # guards floor() against float error on exact sample times


def index(fs, t, rounded=False):
    """Sample index for time t (s). Default: last sample at or before t."""
    return round(fs * t) if rounded else math.floor(fs * t + EPS)


def checked(root, name):
    digests = dict(HASH)
    manifest = Path(__file__).with_name("inputs.sha256")
    for line in manifest.read_text().splitlines():
        sha, f = line.split()
        digests.setdefault(f, sha)
    f = root / name
    with f.open("rb") as s:
        if hashlib.file_digest(s, "sha256").hexdigest() != digests[name]:
            raise SystemExit(f"checksum mismatch: {name}")
    return f


def hms(t):
    h, m, s = (int(x) for x in t.split(":"))
    return 3600 * h + 60 * m + s


class Coda:
    __slots__ = ("row", "tag", "num", "focal_field", "whale", "n", "gaps",
                 "start", "end", "ctype", "on")

    def __init__(self, row, r):
        self.row = row
        self.tag = r["Tag"][2:]
        self.num = r["codaNUM2018"]
        self.focal_field = r["Focal"]
        self.whale = r["Whale"]
        self.n = int(float(r["nClicks"]))
        self.gaps = [float(r[f"ICI{k}"]) for k in range(1, min(self.n, 41))]
        self.start = float(r["TsTo"])            # tag seconds (sensor clock)
        self.end = self.start + sum(self.gaps)   # time of last click
        self.ctype = r["guy_coda_type"]
        self.on = r["TagOnTime"]

    @property
    def claimed(self):
        return self.focal_field == "1.0" or self.whale == "1"

    @property
    def valid(self):
        return (self.focal_field == "1.0" and self.whale == "1" and self.n <= 41
                and len(self.gaps) == self.n - 1 and all(g > 0 for g in self.gaps))


def same(a, b):
    return a.n == b.n and all(abs(x - y) <= TOL for x, y in zip(a.gaps, b.gaps))


def load(root):
    dates_by_num = {}
    with checked(root, "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as s:
        for r in csv.DictReader(s):
            d = r["Date"].replace("/", "-")
            dd, mm, yy = d.split("-")
            dates_by_num[r["codaNUM2018"]] = f"{yy}-{mm}-{dd}"
    codas = defaultdict(list)
    with checked(root, TIMES).open(newline="") as s:
        for i, r in enumerate(csv.DictReader(s), 2):
            codas[r["Tag"][2:]].append(Coda(i, r))
    date = {}
    for tag, cs in codas.items():
        c = Counter(dates_by_num[x.num] for x in cs if x.num in dates_by_num)
        if len(c) != 1:
            raise SystemExit(f"tag {tag}: dates {c}")
        date[tag] = next(iter(c))
        for x in cs:
            x.on = x.on or None
        ons = {x.on for x in cs}
        if len(ons) != 1:
            raise SystemExit(f"tag {tag}: TagOnTime {ons}")
    return codas, date


def clock(cx, cy):
    """Offset (tag-Y seconds minus tag-X seconds) from codas seen on both tags."""
    diffs = [y.start - x.start for x in cx if x.n >= 3 for y in cy if same(x, y)]
    if not diffs:
        return None, 0
    diffs.sort()
    best, lo = (0, 0), 0
    for hi in range(len(diffs)):
        while diffs[hi] - diffs[lo] > 3.0:
            lo += 1
        best = max(best, (hi - lo + 1, -lo))
    n, lo = best[0], -best[1]
    if n < 5:
        return None, n
    return statistics.median(diffs[lo:lo + n]), n


def flags(codas, date):
    """Role-1 codas also present as role-1 on another tag of the same day (both sides)."""
    flagged = set()
    by_day = defaultdict(list)
    for tag in codas:
        by_day[date[tag]].append(tag)
    for day, tags in by_day.items():
        for i, tx in enumerate(tags):
            for ty in tags[i + 1:]:
                fx = [c for c in codas[tx] if c.claimed]
                fy = [c for c in codas[ty] if c.claimed]
                for a in fx:
                    for b in fy:
                        if same(a, b):
                            flagged.add((tx, a.row))
                            flagged.add((ty, b.row))
    return flagged


def sensors(root, tag, date):
    name = next(f"S06/sw{YEAR[date[:4]]}_{tag}prh{r}.mat" for r in ("10", "13")
                if (root / f"S06/sw{YEAR[date[:4]]}_{tag}prh{r}.mat").exists())
    d = loadmat(checked(root, name), variable_names=["p", "pitch", "fs"], squeeze_me=True)
    fs = float(d["fs"])
    if fs not in (10.0, 12.5):
        raise SystemExit(f"{name}: fs {fs}")
    return np.asarray(d["p"], float), np.degrees(np.asarray(d["pitch"], float)), fs


def labels(root, auto):
    out = {}
    with checked(root, "S58B/codamd.csv").open(newline="") as s:
        md = {r["codanum"]: r for r in csv.DictReader(s)}
    with checked(root, "S58B/codasp.csv").open(newline="") as s:
        sp = {r["codanum"]: r for r in csv.DictReader(s)}
    for k, r in md.items():
        if r["focal"] != "True":
            continue
        v = sp.get(k, {}).get("autovbycoda") if auto else r["handv"]
        if auto and sp.get(k, {}).get("focal") != "True":
            v = None
        out[k] = (v, float(r["Duration"]))
    return out


def build(root, auto=False, verbose=True, rounded=False):
    codas, date = load(root)
    flagged = flags(codas, date)
    lab = labels(root, auto)
    tags = sorted(codas)
    pairs, clocks = [], {}
    for i, tx in enumerate(tags):
        for ty in tags[i + 1:]:
            if date[tx] != date[ty]:
                continue
            off, n = clock(codas[tx], codas[ty])
            if verbose:
                print(f"clock {date[tx]} {tx}/{ty}: "
                      f"{'none' if off is None else f'{off:+.3f} s'} from {n} matches")
            if off is not None:
                clocks[tx, ty], clocks[ty, tx] = off, -off
                pairs += [(tx, ty), (ty, tx)]
    sens = {}
    cases, n = [], Counter()
    flag_only = 0
    late = 0   # retained cases where nearest-sample rounding reads after t0
    # also count candidates on same-date pairs without a clock
    for i, tx in enumerate(tags):
        for ty in tags:
            if tx != ty and date[tx] == date[ty] and (tx, ty) not in clocks:
                n["0 no clock for the pair"] += sum(c.claimed for c in codas[tx])
    for tx, ty in pairs:
        off = clocks[tx, ty]
        ca, cb = codas[tx], codas[ty]
        fa = sorted((c for c in ca if c.valid), key=lambda c: c.start)
        fb = sorted((c for c in cb if c.valid), key=lambda c: c.start)
        b_lo, b_hi = (fb[0].start, fb[-1].end) if fb else (np.inf, -np.inf)
        for t in (tx, ty):
            if t not in sens:
                sens[t] = sensors(root, t, date[t])
        pa, qa, fsa = sens[tx]
        pb, qb, fsb = sens[ty]
        for a in sorted((c for c in ca if c.claimed), key=lambda c: c.start):
            t0 = a.end
            tb = t0 + off
            if not a.valid:
                n["1 invalid caller coda"] += 1
                continue
            hist_a = [c for c in ca if c.claimed and t0 - HIST <= c.end <= t0]
            hist_b = [c for c in cb if c.claimed and tb - HIST <= c.end <= tb]
            touched = any((tx, c.row) in flagged for c in hist_a) or any(
                (ty, c.row) in flagged for c in hist_b)
            if touched:
                n["2 cross-view duplicate in cue or history"] += 1
                v = lab.get(a.num)
                if v and v[0] in ("a", "i"):
                    flag_only += 1
                continue
            v = lab.get(a.num)
            if not v or v[0] not in ("a", "i") or abs(v[1] - sum(a.gaps)) > 0.001:
                n["3 no usable category"] += 1
                continue
            if not (b_lo <= tb <= b_hi):
                n["4 B tag outside annotated on-animal span"] += 1
                continue
            kb, ka = index(fsb, tb, rounded), index(fsa, t0, rounded)
            h, ha = round(fsb * HORIZON), round(fsa * HORIZON)
            if (kb - h < 0 or kb + h >= len(pb) or ka - ha < 0 or ka >= len(pa)
                    or not np.isfinite(pb[kb - h:kb + h + 1]).all()
                    or not np.isfinite(qb[kb - h:kb + h + 1]).all()
                    or not np.isfinite(pa[ka - ha:ka + 1]).all()):
                n["5 sensor coverage"] += 1
                continue
            ph = round(fsb * PITCH_H)
            nxt = [c for c in fa if c.start > t0 + HORIZON and c.num in lab
                   and lab[c.num][0] in ("a", "i")]
            feats = [pb[kb], pb[kb] - pb[kb - h], qb[kb], abs(qb[kb] - qb[kb - ph]),
                     pa[ka], pa[ka] - pa[ka - ha],
                     float(a.ctype == "1+1+3"), float(a.n),
                     float(sum(c.valid for c in hist_a)),
                     float(sum(c.valid for c in hist_b))]
            cases.append(dict(
                date=date[tx], pair=(tx, ty), row=a.row, t0=t0, ctype=a.ctype,
                cue=float(v[0] == "i"),
                placebo=(float(lab[nxt[0].num][0] == "i") if nxt else None),
                y=pb[kb + h] - pb[kb], y2=abs(qb[kb + ph] - qb[kb]),
                pre=pb[kb] - pb[kb - h], x=feats))
            n["retained"] += 1
            late += round(fsb * tb) > math.floor(fsb * tb + EPS) or \
                round(fsa * t0) > math.floor(fsa * t0 + EPS)
    total = sum(n.values())
    if verbose:
        print(f"flagged role-1 rows (both sides): {len(flagged)}")
        print(f"cases removed by the cross-view rule that otherwise had a category: {flag_only}")
        for k in sorted(n):
            print(f"  {n[k]:5d}  {k}")
        print(f"retained cases where the nearest sample lies after t0 on A or B: {late}")
        print(f"candidates {total} = retained {n['retained']} + excluded {total - n['retained']}")
        pc = Counter((c["date"], c["pair"]) for c in cases)
        for (day, (x, y)), k in sorted(pc.items()):
            print(f"  retained {day} caller {x} -> recipient {y}: {k}")
    return cases


def ridge(X, y, train):
    mu = X[train].mean(0)
    sd = X[train].std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    P = np.eye(Z.shape[1]) * RIDGE
    P[0, 0] = 0
    beta = np.linalg.solve(Z[train].T @ Z[train] + P, Z[train].T @ y[train])
    return Z @ beta, beta


def lodo(cases, y, cue, dates=None, drop=None):
    """Leave-one-date-out savings. Returns per-date (n, base, cue) and per-case errors."""
    X = np.array([c["x"] if drop is None else [v for j, v in enumerate(c["x"]) if j != drop]
                  for c in cases])
    d = np.array([c["date"] for c in cases])
    dates = sorted(set(d)) if dates is None else dates
    out, signs = {}, []
    eb, ec = np.full(len(y), np.nan), np.full(len(y), np.nan)
    for day in dates:
        test, train = d == day, d != day
        if not test.any() or not train.any():
            continue
        pb, _ = ridge(X, y, train)
        pc, beta = ridge(np.column_stack([X, cue]), y, train)
        eb[test], ec[test] = (y - pb)[test] ** 2, (y - pc)[test] ** 2
        out[day] = (int(test.sum()), eb[test].mean(), ec[test].mean())
        signs.append(np.sign(beta[-1]))
    mean = np.mean([b - c for _, b, c in out.values()])
    return mean, out, eb, ec, signs


def exchanges(cases):
    ex, last = [], {}
    for i in sorted(range(len(cases)), key=lambda i: (cases[i]["pair"], cases[i]["t0"])):
        c = cases[i]
        k = c["pair"]
        if k in last and c["t0"] - last[k][1] < 30:
            ex[last[k][0]].append(i)
        else:
            ex.append([i])
            last[k] = (len(ex) - 1, None)
        last[k] = (last[k][0], c["t0"])
    return ex


def report(cases, details):
    rng = np.random.default_rng(20261220)
    y = np.array([c["y"] for c in cases])
    y2 = np.array([c["y2"] for c in cases])
    cue = np.array([c["cue"] for c in cases])
    d = np.array([c["date"] for c in cases])
    dates = sorted(set(d))
    ex = exchanges(cases)
    exd = Counter(cases[e[0]]["date"] for e in ex)
    print("\nDescriptive, by date (B displacement next 10 s, m, mean ± sd):")
    pre = np.array([c["pre"] for c in cases])
    print("date        cases  a   i  exch  mean_a    mean_i   pitch|a  pitch|i  pre_a    pre_i")
    for day in dates:
        m = d == day
        a, i = m & (cue == 0), m & (cue == 1)

        def ms(v, k):
            return f"{v[k].mean():+.3f}" if k.any() else "   —  "
        print(f"{day}  {m.sum():5d} {a.sum():3d} {i.sum():3d} {exd[day]:5d}  "
              f"{ms(y, a)}±{(y[a].std() if a.sum() else 0):.2f}  {ms(y, i)}±{(y[i].std() if i.sum() else 0):.2f}"
              f"  {ms(y2, a)}  {ms(y2, i)}  {ms(pre, a)}  {ms(pre, i)}")
    eligible = [day for day in dates if (d == day).sum() >= 10
                and 0 < cue[d == day].sum() < (d == day).sum()]
    print(f"dates with >=10 cases and both categories: {len(eligible)} {eligible}")

    def show(name, yy, cc, sub=None, drop=None, dd=None):
        cs = cases if sub is None else [cases[i] for i in sub]
        yy = yy if sub is None else yy[sub]
        cc = cc if sub is None else cc[sub]
        mean, per, eb, ec, signs = lodo(cs, yy, cc, dates=dd, drop=drop)
        print(f"\n{name}: date-mean saving {mean:+.6f}; positive on "
              f"{sum(b > c for _, b, c in per.values())}/{len(per)} dates; "
              f"cue coefficient signs {[int(s) for s in signs]}")
        for day, (k, b, c) in per.items():
            print(f"  {day}  n={k:4d}  base {b:.6f}  cue {c:.6f}  saving {b - c:+.6f}")
        return mean, per, eb, ec

    obs, per, eb, ec = show("PRIMARY B displacement next 10 s", y, cue)
    # label shuffle within date x rhythm type
    strata = defaultdict(list)
    for i, c in enumerate(cases):
        strata[c["date"], c["ctype"]].append(i)
    ge = 0
    for _ in range(999):
        perm = cue.copy()
        for idx in strata.values():
            perm[idx] = rng.permutation(cue[idx])
        if lodo(cases, y, perm)[0] >= obs:
            ge += 1
    print(f"label shuffle within date x type: p = {(1 + ge) / 1000:.3f} ({ge}/999 >= observed)")
    # cluster bootstrap of pooled saving
    diff = eb - ec
    byd = defaultdict(list)
    for e in ex:
        byd[cases[e[0]]["date"]].append(e)
    boots = []
    for _ in range(2000):
        idx = [i for day in byd for j in rng.integers(len(byd[day]), size=len(byd[day]))
               for i in byd[day][j]]
        boots.append(diff[idx].mean())
    print(f"pooled saving {diff.mean():+.6f} per case; exchange bootstrap 95% "
          f"[{np.percentile(boots, 2.5):+.6f}, {np.percentile(boots, 97.5):+.6f}] "
          f"over {len(ex)} exchanges")
    # future placebo on the subset that has one
    sub = np.array([i for i, c in enumerate(cases) if c["placebo"] is not None])
    plc = np.array([c["placebo"] for c in cases if c["placebo"] is not None])
    print(f"\nfuture placebo subset: {len(sub)} of {len(cases)} cases")
    o_sub = show("  observed category on placebo subset", y, cue, sub=sub)[0]
    p_sub = lodo([cases[i] for i in sub], y[sub], plc)[0]
    print(f"  placebo (A's next labelled coda after t0+10 s): date-mean saving {p_sub:+.6f} "
          f"vs observed {o_sub:+.6f}")
    # already underway: B displacement in the 10 s before t0
    show("PRE-t0 check: B displacement previous 10 s (column dropped)", pre, cue, drop=1)
    # dominant date dropped from training and testing
    big = Counter(d).most_common(1)[0][0]
    keep = np.array([i for i in range(len(cases)) if d[i] != big])
    show(f"DOMINANT date {big} removed and refit", y, cue, sub=keep)
    obs2 = show("SECONDARY |pitch change| next 5 s", y2, cue)[0]
    ge2 = 0
    for _ in range(999):
        perm = cue.copy()
        for idx in strata.values():
            perm[idx] = rng.permutation(cue[idx])
        if lodo(cases, y2, perm)[0] >= obs2:
            ge2 += 1
    print(f"  post hoc (not in plan): label shuffle for the secondary, p = {(1 + ge2) / 1000:.3f}")
    p2 = lodo([cases[i] for i in sub], y2[sub], plc)[0]
    o2 = lodo([cases[i] for i in sub], y2[sub], cue[sub])[0]
    print(f"  post hoc (not in plan): secondary future placebo {p2:+.6f} vs observed {o2:+.6f} on the placebo subset")
    if details:
        print("\nPer case: date pair S19A-row cue y(next10) pre(prev10) baseline_err cue_err")
        for i, c in enumerate(cases):
            print(f"  {c['date']} {c['pair'][0]}->{c['pair'][1]} row {c['row']} "
                  f"{'i' if c['cue'] else 'a'} {c['y']:+.3f} {c['pre']:+.3f} "
                  f"{eb[i]:.4f} {ec[i]:.4f}")
    return obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--auto", action="store_true", help="automated category (sensitivity)")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--rounded", action="store_true",
                    help="earlier version: nearest-sample indexes (can read after t0)")
    a = ap.parse_args()
    print("sensor index:", "nearest sample (earlier version)" if a.rounded
          else "last sample at or before t0")
    cases = build(a.root, auto=a.auto, rounded=a.rounded)
    report(cases, a.details)


if __name__ == "__main__":
    main()
