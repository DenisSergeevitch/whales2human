"""T-887. Does the intervening third gap predict a return above the prior median?"""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import xlrd


MAY = ("2018-05-20", "2018-05-23")
SKIP = {"sw140b_Coda_27", "sw143a_Coda_8"}


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    gaps: tuple
    role: int
    identity: int

    @property
    def end(self):
        return self.start + sum(self.gaps)


class Trial(NamedTuple):
    day: str
    rec: str
    rows: tuple
    base: list
    extra: list
    median: int
    incoming: int
    target: bool


def read(table, folder):
    if sha256(table.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Check S19A version")
    days = defaultdict(list)
    with table.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            assert day.timetuple().tm_yday == int(tag[2:5])
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{j}"] or 0)*10**7) for j in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            ident = int(r["IDN"])
            role = 1 if r["Focal"] == "1.0" and r["Whale"] == "1" and ident > 0 else (
                0 if r["Focal"] == "0.0" and r["Whale"] == "2" and ident == 0 else -1)
            days[day.isoformat()].append(Call(i, tag, r["REC"], round(float(r["TsTo"])*10**7),
                                              gaps, role, ident))
    pins = Path(__file__).with_name("inputs.sha256")
    for line in pins.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        rec = path.stem
        day = {"sw140": MAY[0], "sw143": MAY[1]}[rec[:5]]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = [round(v*60000) for v in r[4:] if v != ""]
            assert len(times) == r[0] and times == sorted(set(times))
            gaps = tuple(b-a for a, b in zip(times, times[1:]))
            role = int(r[1]) if r[1] in (0, 1) else -1
            days[day].append(Call(i+1, rec[:6], rec, times[0], gaps, role, 1))
    assert len({c.rec for d in MAY for c in days[d]}) == 27
    return days


def trial(day, p, a, b, sec):
    ref = p.gaps[:3]
    m = median(ref)
    base = [log(g/sec) for g in (*ref, *b.gaps[:2])]
    for c in (p, a):
        base.extend((log(sum(c.gaps)/sec), log(len(c.gaps)+1)))
    base.extend((log((a.start-p.start)/sec), log((b.start-a.end)/sec)))
    extra = [log(m/sec), log(max(ref)/min(ref)),
             sum(g < ref[2] for g in ref[:2]), int(ref[2] > m)]
    for g in b.gaps[:2]:
        extra.extend((int(g > m), abs(log(g/m))))
    return Trial(day, b.rec, (p.row, a.row, b.row), base, extra, m, a.gaps[2], b.gaps[2] > m)


def extract(days):
    rows = []
    for day, calls in sorted(days.items()):
        may = day in MAY
        sec = 60000 if may else 10**7
        if not may:
            counts = Counter(c.tag for c in calls if c.gaps and c.role == 1
                             and c.identity != 9999 and "_" in c.rec)
            selected = max(sorted({c.tag for c in calls}), key=lambda k: counts[k])
        veto = set()
        for x, y in combinations(calls, 2):
            if x.tag == y.tag or not x.gaps or len(x.gaps) != len(y.gaps):
                continue
            if not may and not x.role == y.role == 1:
                continue
            if all(abs(i-j) < sec//500 for i, j in zip(x.gaps, y.gaps)):
                veto.update((x, y))
        groups = defaultdict(list)
        for c in calls:
            if may or (c.tag == selected and "_" in c.rec):
                groups[c.rec].append(c)
        count = Counter()
        ordered = []
        for rec, seq in sorted(groups.items()):
            starts = Counter(c.start for c in seq)
            seq.sort(key=lambda c: (c.start, c.row))
            for p, a, b in zip(seq, seq[1:], seq[2:]):
                if rec in SKIP:
                    count["disputed"] += 1
                elif any(c in veto or starts[c.start] > 1 or len(c.gaps) < 3 or
                         min(c.gaps[:3]) < sec//100 for c in (p, a, b)):
                    count["quality"] += 1
                elif (p.role, a.role, b.role) != (1, 0, 1) or p.identity != b.identity or p.identity == 9999:
                    count["roles"] += 1
                elif p.end >= a.start or b.start-a.end < sec//20 or max(a.start-p.start, b.start-a.start) > 30*sec:
                    count["timing"] += 1
                else:
                    count["kept"] += 1
                    index = (rec, b.start) if may else (b.start, rec)
                    ordered.append((index, trial(day, p, a, b, sec)))
        print("selection", day, "S04" if may else selected, len(groups), sum(count.values()), dict(count))
        rows.extend(t for _, t in sorted(ordered))
    return rows


def subset(rows, thin):
    seen, out = set(), []
    for t in rows:
        keys = {(t.rec, i) for i in t.rows}
        if thin and not seen.isdisjoint(keys):
            continue
        seen.update(keys)
        out.append(t)
    counts = Counter(t.day for t in out)
    print("disjoint" if thin else "all", "before date floor", dict(counts))
    return [t for t in out if counts[t.day] >= 2]


def fit(x, y, train):
    mean, scale = x[train].mean(axis=0), x[train].std(axis=0)
    scale[scale < 1e-12] = 1
    z = (x[train]-mean)/scale
    m = y[train].mean()
    b = np.linalg.solve(z.T@z + 10*np.eye(z.shape[1]), z.T@(y[train]-m))
    return lambda v: m + ((v-mean)/scale)@b, b[-1]


def score(rows, mode, out):
    days = np.array([t.day for t in rows])
    m = np.array([t.median for t in rows])
    a = np.array([t.incoming for t in rows])
    y = np.array([t.target for t in rows], dtype=float)
    x = np.array([t.base + ([] if mode == "screen" else t.extra) for t in rows])
    z = np.c_[x, a > m]
    summary, source_dates = [], []
    print("mode day n events switchable base full donor constant slope")
    for day in sorted(set(days)):
        if mode == "screen" and day in MAY:
            continue
        idx = np.flatnonzero(days == day)
        train = (days != day) & ~np.isin(days, MAY)
        plain, _ = fit(x, y, train)
        model, slope = fit(z, y, train)

        def loss(prediction):
            return (np.clip(prediction, 0, 1)-y[idx])**2

        base, full = loss(plain(x[idx])), loss(model(z[idx]))
        constant = loss(y[train].mean())
        donors, switch = [], np.zeros(len(idx), dtype=bool)
        for step in range(1, len(idx)):
            alternate = z[idx].copy()
            alternate[:, -1] = np.roll(a[idx], step) > m[idx]
            switch |= alternate[:, -1] != z[idx, -1]
            donors.append(loss(model(alternate)))
        donor = np.mean(donors, axis=0)
        metrics = np.stack([base, full, donor, constant], axis=1)
        date_result = np.r_[metrics.mean(axis=0), slope]
        print(mode, day, len(idx), int(sum(y[idx])), sum(switch), *(f"{v:.8f}" for v in date_result))
        if day not in MAY:
            summary.append(date_result)
            source_dates.append(day)
        for j, i in enumerate(idx):
            t = rows[i]
            out.append((mode, day, t.rec, *t.rows, int(z[i, -1]), int(y[i]), int(switch[j]), *metrics[j], slope))
    results = np.array(summary)
    print("mean S19A", mode, *(f"{v:.9f}" for v in results.mean(axis=0)))
    for name, k in (("base", 0), ("donor", 2), ("constant", 3)):
        gains = results[:, k] - results[:, 1]
        boot = np.random.default_rng(3883).choice(gains, size=(9999, len(gains))).mean(axis=1)
        lo, hi = np.quantile(boot, [.025, .975])
        omit = (gains.sum()-gains)/(len(gains)-1)
        if name == "base" and mode == "strong":
            print("omit base gain", *[f"{d}={v:+.8f}" for d, v in zip(source_dates, omit)])
        print(name, f"{gains.mean():+.8f} [{lo:+.8f},{hi:+.8f}] wins {sum(gains > 1e-12)}",
              f"omit {min(omit):+.8f} to {max(omit):+.8f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    raw = extract(read(args.s19a, args.data))
    rows = subset(raw, False)
    out = []
    score(rows, "screen", out)
    score(rows, "strong", out)
    score(subset(raw, True), "disjoint", out)
    for mode in ("strong", "disjoint"):
        for source in ("S19A", *MAY):
            selected = [r for r in out if r[0] == mode and
                        (source == "S19A" if r[1] not in MAY else r[1] == source)]
            print(mode, source, "recordings", len({r[2] for r in selected}),
                  "rows", len({(r[2], v) for r in selected for v in r[3:6]}),
                  "cue/target/switch", Counter(r[6:9] for r in selected))
            print("largest loss", *max(selected, key=lambda r: r[10]-r[9])[:12])
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow("mode day rec P A B cue target switch base full donor fixed slope".split())
            writer.writerows(out)
