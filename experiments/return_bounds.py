"""T-894. Selection adapted from T-887 at 1898b159. Two new binary forecasts."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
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
    pg: tuple
    ag: tuple
    bg: tuple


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
    base = [log(g/sec) for g in (*ref, *b.gaps[:2])]
    for c in (p, a):
        base.extend((log(sum(c.gaps)/sec), log(len(c.gaps)+1)))
    base.extend((log((a.start-p.start)/sec), log((b.start-a.end)/sec)))
    ag, bg = a.gaps[:3], b.gaps[:3]
    lo, hi = min(ref), max(ref)
    extra = [log(ag[0]/sec),log(ag[1]/sec),log(hi/lo),
             log(ag[1]/ag[0]),log(bg[1]/bg[0])]
    extra += [int(lo <= g <= hi) for g in (*ag[:2],*bg[:2])]
    return Trial(day, b.rec, (p.row, a.row, b.row), base, extra, ref, ag, bg)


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


def label(p, g, rule):
    if rule == "third-echo":
        return int(g[2] > max(g[:2]))
    return int(min(p) <= g[2] <= max(p))


def score(rows, rule, mode, writer):
    day = np.array([t.day for t in rows])
    dev = ~np.isin(day, MAY)
    cue = np.array([label(t.pg, t.ag, rule) for t in rows])
    x = np.array([t.base + ([] if mode == "screen" else t.extra) for t in rows])
    z = np.c_[x, cue]
    y = np.array([label(t.pg, t.bg, rule) for t in rows])
    results, totals, cases = [], [], []
    for d in sorted(set(day)):
        test = day == d
        train = dev & ~test
        base, _ = fit(x, y, train)
        model, slope = fit(z, y, train)
        records = []
        indices = np.where(test)[0]
        for i in indices:
            t = rows[i]
            donors = [label(t.pg, rows[j].ag, rule) for j in indices if i != j]
            switch = int(any(c != cue[i] for c in donors))
            def loss(v):
                return (np.clip(v, 0, 1)-y[i])**2
            b, q = loss(base(x[i])), loss(model(z[i]))
            r = np.mean([loss(model(np.r_[x[i], a])) for a in donors])
            c = loss(y[train].mean())
            loc = [mode, rule, d, t.rec, *t.rows]
            writer.writerow(loc + [cue[i], y[i], switch, b, q, r, c, slope])
            cases.append((q-b, loc, b, q, y[i]))
            records.append([b, q, r, c, slope, switch, y[i]])
        means = np.mean(records, axis=0)[:5]
        counts = [len(records), *np.sum(records, axis=0)[5:].astype(int)]
        print(mode, rule, d, *counts, *np.round(means, 8))
        if d not in MAY:
            results.append(means)
            totals.append(counts)
    vec = np.array(results)
    print(mode, rule, "dev", *np.sum(totals, axis=0), *np.round(vec.mean(0), 9))
    rng = np.random.default_rng(3901)
    ids = rng.integers(0,len(vec),size=(9999,len(vec)))
    for col, rival in [(0,"base"), (2,"donor"), (3,"rate")]:
        gain = vec[:,col]-vec[:,1]
        omit = (gain.sum()-gain)/(len(vec)-1)
        bounds = np.quantile(gain[ids].mean(1),[.025,.975])
        print(rival, *np.round([gain.mean(),*bounds,min(omit),max(omit)],8),
              "wins", sum(gain > 1e-12))
    for source in ("dev", *MAY):
        worst = max(t for t in cases if (t[1][2] if t[1][2] in MAY else "dev") == source)
        print("miss", source, *worst[1], *worst[2:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("s19a","folder","detail"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    all_rows = extract(read(args.s19a, args.folder))
    with args.detail.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow("mode rule day REC P A B cue target can_change base added donor rate slope".split())
        for mode in ("screen","strong","disjoint"):
            rows = subset(all_rows, mode=="disjoint")
            for rule in ("third-echo", "prior-pocket"):
                score(rows, rule, mode, writer)
