"""Forecast the next gap in B from a continuing A click. See within-gap-phase-plan.md."""
import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean

import xlrd

MS = 1_000_000
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
DAYS = {**DEV, "sw103a": "20160412", "sw140a": "20180520", "sw140b": "20180520", "sw143a": "20180523"}
HASHES = {f: h for h, f in (r.split() for r in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
HASHES["S19A/retag.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def ns(x):
    return round(Decimal(str(x))*10**9)


def log(*args):
    print(*args, file=sys.stderr)


def group(seq, key):
    groups = defaultdict(list)
    for x in seq:
        groups[key(x)].append(x)
    return groups


@dataclass(frozen=True)
class Series:
    rec: str
    line: int
    role: int
    times: tuple

    @property
    def clock(self):
        return self.rec if "_Coda_" in self.rec else self.rec[:6]


def load(root):
    for f, pin in sorted(HASHES.items()):
        if f not in {"S01/sperm-whale-dialogues.csv", "S19A/retag.csv"} and not f.startswith("S04/"):
            continue
        path = root/f
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError("Checksum mismatch for "+f)
        if f.startswith("S04/"):
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if path.stem in {"sw140b_Coda_27", "sw143a_Coda_8"}:
                log("skip disputed", path.stem, sheet.nrows-1)
                continue
            if not set(sheet.col_values(1)[1:]) <= {0, 1}:
                log("skip roles", path.stem, sheet.nrows-1)
                continue
            for j in range(1, sheet.nrows):
                row = sheet.row_values(j)
                yield "S04", Series(path.stem, j+1, int(row[1]), tuple(ns(t) for t in row[4:] if t != ""))
        else:
            with path.open(encoding="utf-8-sig", newline="") as inp:
                for line, r in enumerate(csv.DictReader(inp), 2):
                    if ("Tag" in r and r["Tag"] != "sw103a") or ("Tag" not in r and r["REC"][:6] not in DEV):
                        continue
                    gaps = (ns(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"])))
                    ticks = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
                    yield f.split("/")[0], Series(r["REC"], line, int(r["Whale"]), ticks)


def sign(x):
    return int(x > 0) - int(x < 0)


@dataclass
class Case:
    b: Series
    k: int   # zero based internally
    a: Series
    j: int
    clean: int | None = None
    rotated: int | None = None
    first: int | None = None

    @property
    def date(self):
        return DAYS[self.b.rec[:6]]

    @property
    def r(self):
        return self.b.times[self.k]

    @property
    def u(self):
        return self.a.times[self.j]-self.b.times[self.k-1]

    @property
    def p(self):
        return self.b.times[self.k-1]-self.b.times[self.k-2]

    @property
    def g(self):
        return self.r-self.b.times[self.k-1]

    @property
    def y(self):
        if self.k+1 < len(self.b.times):
            return self.b.times[self.k+1]-self.r

    def s(self, offset=0):
        return sign(2*self.u-self.g-offset)

    def error(self, method, offset=0):
        g, y = self.g + offset, self.y - offset
        if method == "repeat":
            return abs(g-y)/MS
        cue = {"mean": 0, "phase": self.s(offset), "reverse": -self.s(offset),
               "synthetic": sign(self.p-g), "prior": sign(2*self.u-self.p),
               "rotate": self.rotated, "subtract": -1}[method]
        return abs((self.p+g)/2 + 5*MS*cue-y)/MS

    def gain(self):
        return self.error("mean")-self.error("phase")

    def fields(self):
        return (self.b.rec, self.b.line, self.k+1, self.a.line, self.j+1, self.p, self.g,
                self.u, self.y, self.s(), sign(self.p-self.g), sign(2*self.u-self.p),
                self.clean, self.rotated, self.first)


class Clock:
    def __init__(self, series):
        self.events = sorted(((t, row, j) for row in series for j, t in enumerate(row.times)),
                             key=lambda x: x[0])
        self.times = [x[0] for x in self.events]

    def others(self, row, left, right):
        lo, hi = bisect_left(self.times, left), bisect_right(self.times, right)
        return [(r, j) for _, r, j in self.events[lo:hi] if r != row]


def attempt(b, k, clock):
    before, left, right = b.times[k-2:k+1]
    p, g = left-before, right-left
    if min(p, g) < 30*MS or max(p, g) > 300*MS or 5*max(p, g) > 6*min(p, g):
        return "irregular"
    candidates = clock.others(b, left, right)
    if len(candidates) != 1:
        return "empty" if not candidates else "crowded"
    (a, j), = candidates
    t = a.times[j]
    if min(t-left, right-t) <= 2*MS:
        return "edge"
    if a.role == b.role:
        return "same label"
    if j == 0 or a.times[j-1] >= left:
        return "onset"
    if not 30*MS <= t-a.times[j-1] <= 300*MS:
        return "A interval"
    return Case(b, k, a, j)


def clean(case, clocks, source):
    for r, i, n in ((case.b, case.k+1, 4), (case.a, case.j, 2)):
        if source == "S01" and r.line in (2100, 2152):
            return 0
        for t in r.times[i-n+1:i+1]:
            if clocks[r.clock].others(r, t-2*MS, t+2*MS):
                return 0
    return 1


def select(rows, source, trace=False):
    clocks = {key: Clock(items) for key, items in group(rows, lambda x: x.clock).items()}
    positions, status = Counter(), Counter()
    for rec, items in sorted(group(rows, lambda r: r.rec).items()):
        clock, scored = Clock(items), []
        for b in items:
            for k in range(2, len(b.times)):
                f = attempt(b, k, clock)
                if isinstance(f, str):
                    positions[f] += 1
                    if trace:
                        print(rec, b.line, k+1, f, sep="\t")
                    continue
                positions["eligible"] += 1
                if f.y is None:
                    status["missing"] += 1
                    yield f
                else:
                    f.clean = clean(f, clocks, source)
                    status["scored"] += 1
                    scored.append(f)
                break
            else:
                state = "short" if len(b.times)<3 else "no match"
                status[state] += 1
                if trace:
                    print(rec, b.line, "-", state, sep="\t")
        seen = set()
        scored.sort(key=lambda f: (f.r, f.b.line))
        for i, f in enumerate(scored):
            f.first = int(f.a.line not in seen)
            seen.add(f.a.line)
            if len(scored) > 1:
                f.rotated = scored[i-1].s()
            yield f
    log("scanned", positions.total(), dict(sorted(positions.items())), "series", dict(sorted(status.items())))
    assert status.total() == len(rows)


def summary(name, cases, offset=0, rotation=False):
    if not cases:
        log(name, "no scores")
        return
    days = group(cases, lambda f: f.date)
    def score(method):
        return mean(mean(f.error(method, offset) for f in bucket) for bucket in days.values())
    methods = ["mean", "phase", "repeat", "reverse", "synthetic", "prior"]
    if rotation:
        methods.append("rotate")
    log(name, "n", len(cases), "dates", len(days), "early/tie/late",
        *(sum(f.s(offset)==s for f in cases) for s in (-1,0,1)),
        *(f"{m}={score(m):.6f}" for m in methods),
        f"gain={score('mean')-score('phase'):+.6f}", "changed signs", sum(f.s()!=f.s(offset) for f in cases))


def after_scoring(scored):
    """Post hoc. Does always shortening do as well on the planned lead subset?"""
    eligible = [f for f in scored if f.g-f.u >= 50*MS]
    for name, cases in (("lead", eligible), ("clean lead", [f for f in eligible if f.clean])):
        groups = group(cases, lambda f: f.date)
        for d, bucket in sorted(groups.items()):
            log("post hoc", name, d, len(bucket), "early", sum(f.s()<0 for f in bucket),
                *(f"{m}={mean(f.error(m) for f in bucket):.6f}" for m in ("mean","phase","subtract")))
        if not groups:
            continue
        for omit in [None] + (sorted(groups) if len(groups)>1 else []):
            included = [g for d,g in groups.items() if d!=omit]
            log("post hoc", name, "omit", omit, sum(map(len, included)),
                *(f"{m}={mean(mean(f.error(m) for f in g) for g in included):.6f}"
                  for m in ("mean","phase","subtract")))


def report(source, rows, args):
    log(source, "series", len(rows), "clicks", sum(len(b.times) for b in rows),
        "excerpts", len({b.rec for b in rows}))
    accepted = list(select(rows, source, args.exclusions))
    if args.cases:
        for f in accepted:
            print(*("NA" if v is None else v for v in f.fields()), sep="\t")
    scored = [f for f in accepted if f.y is not None]
    by_a = Counter(f.a for f in scored)
    log("scored excerpts", len({f.b.rec for f in scored}), "A rows", len(by_a),
        "reused A rows", sum(n>1 for n in by_a.values()), "B rows using repeated As", sum(n for n in by_a.values() if n>1))
    log("wins holds losses", *(sum(sign(f.gain())==s for f in scored) for s in (1,0,-1)),
        "upper bound below 50/100 ms", *(sum(f.g+f.y-f.u<t*MS for f in scored) for t in (50,100)))
    summary("all", scored)
    dates = sorted({DAYS[r.rec[:6]] for r in rows})
    for d in dates:
        log("missing", d, sum(f.date==d and f.y is None for f in accepted))
        summary(d, [f for f in scored if f.date==d])
    if len(dates)>1:
        for d in dates:
            summary("omit"+d, [f for f in scored if f.date!=d])
    summary("rotation", [f for f in scored if f.rotated is not None], rotation=True)
    for off in (-2, 2):
        summary(f"offset{off}", scored, off*MS)
    summary("role1", [f for f in scored if f.b.role==1])
    summary("lead50", [f for f in scored if f.g-f.u>=50*MS])
    summary("third", [f for f in scored if f.k==2])
    summary("clean", [f for f in scored if f.clean])
    summary("first", [f for f in scored if f.first])
    after_scoring(scored)
    if scored:
        for which in (min,max):
            f = which(scored, key=lambda x: x.gain())
            log("example", *f.fields(), "gain", f.gain())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--cases", action="store_true")
    flags.add_argument("--exclusions", action="store_true")
    args = parser.parse_args()
    panels = defaultdict(list)
    for source, row in load(args.root):
        panels[source].append(row)
    for source in ("S01", "S19A", "S04"):
        report(source, panels[source], args)
