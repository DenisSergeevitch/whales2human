"""A conditional check of where the next annotated coda stretches."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import xlrd

MS = 1_000_000  # integer ns for arithmetic only
TEN = 10_000 * MS
DEV = "sw106a sw114b sw119b sw061b sw078a sw085a sw090a".split()
CSV_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXTRA = {
    19: "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
    21: "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
    26: "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea",
}


def ns(x):
    return round(Decimal(str(x)) * 10**9)


class Call(NamedTuple):
    day: str
    tag: str
    rec: str
    row: int
    wearer: int
    clicks: tuple

    @property
    def gaps(self):
        return tuple(v-u for u, v in pairwise(self.clicks))

    @property
    def valid(self):
        return bool(self.gaps) and min(self.gaps) > 0


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input {path.name}")


def read(source, may, extra):
    verify(source, CSV_SHA)
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"]
            day = date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(tag[2:5])-1)
            gaps = (ns(r.get(f"ICI{k}") or 0) for k in range(1, int(r["nClicks"])))
            clicks = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
            yield Call(str(day), tag, r["REC"], i, int(float(r["Focal"] or -1)), clicks)
    manifest = Path(__file__).resolve().parents[1] / "inputs.sha256"
    files = [(may / Path(s).name, h) for h, s in
             map(str.split, manifest.read_text().splitlines()) if s.startswith("S04/")]
    assert len(files) == 27
    files += [(extra / f"sw140b_Coda_{i}.xls", h) for i, h in EXTRA.items()]
    for path, digest in files:
        verify(path, digest)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        day = "2018-05-20" if path.name.startswith("sw140") else "2018-05-23"
        for j in range(1, sh.nrows):
            count, flag, _, _, *times = sh.row_values(j)
            clicks = tuple(ns(t) for t in times if t != "")
            assert len(clicks) == count and flag in (0, 1, "")
            yield Call(day, path.stem[:6], path.stem, j+1,
                       int(flag) if flag != "" else -1, clicks)


def match(u, v):
    return len(u) == len(v) and all(abs(x-y) <= 2*MS for x, y in zip(u, v))


def target(c, marks, shift):
    left, right = c.clicks[0], c.clicks[-1]
    near = []
    for t, a in marks:
        if left <= t <= right:
            if shift:
                t = left + (t-left+shift*MS) % (right-left)
            for k, u in enumerate(c.clicks, 1):
                d = abs(t-u)
                if d < 4*MS:
                    return "shared"
                if 2 <= k <= 4 and d <= 25*MS:
                    near.append((d, k, t, a))
    if not near:
        return "no_hit"
    _, k, _, a = min(near)
    return k, a


def gain(actual, forecast):
    return (abs(actual-forecast) - abs(actual-forecast-5*MS)) / MS


class Case(NamedTuple):
    p: Call
    c: Call
    a: Call
    n: Call
    k: int
    strict: bool

    def scores(self):
        g = [gain(z, (x+y)/2) for x, y, z in
             zip(self.p.gaps[:3], self.c.gaps[:3], self.n.gaps[:3])]
        i = self.k-2
        return (g[i], gain(self.n.gaps[i], self.c.gaps[i]), g[(i+1)%3],
                g[(i+2)%3], gain(self.c.gaps[i], self.p.gaps[i]))


def select(calls, primary, shift=0):
    groups, ix = defaultdict(list), defaultdict(list)
    for c in calls:
        if primary(c):
            groups[c.day, c.tag, c.rec].append(c)
        if c.valid:
            ix[c.day, len(c.clicks), c.wearer].append((c, c.gaps))

    def links(x, who):
        gaps = x.gaps
        return [v for v, g in ix[x.day, len(x.clicks), who]
                if v.tag != x.tag and match(gaps, g)]

    cases, totals = [], Counter()
    for key in sorted(groups):
        block = sorted(groups[key], key=lambda v: (v.clicks[0], v.row))
        totals["records"] += 1
        totals["codas"] += len(block)
        totals["no_role"] += sum(v.wearer == -1 for v in block)
        totals["clicks"] += sum(len(v.clicks) for v in block)
        bs = [v for v in block if v.wearer == 1]
        marks = [(t, a) for a in block if a.wearer == 0 and a.valid for t in a.clicks]
        for j, c in enumerate(bs):
            totals["B"] += 1
            if not j or not c.valid or len(c.clicks) < 4:
                totals["no_history_or_short"] += 1
                continue
            p = bs[j-1]
            if not (p.valid and len(p.clicks) >= 4
                    and 0 < c.clicks[0] - p.clicks[-1] <= TEN):
                totals["bad_prior"] += 1
                continue
            hit = target(c, marks, shift)
            if isinstance(hit, str):
                totals[hit] += 1
                continue
            k, a = hit
            totals["hit"] += 1
            if j+1 == len(bs) or bs[j+1].clicks[0] - c.clicks[-1] > TEN:
                totals["missing"] += 1
                continue
            n = bs[j+1]
            if n.clicks[0] <= c.clicks[-1]:
                totals["underway"] += 1
            elif len(n.clicks) < k:
                totals["missing_k"] += 1
            elif len(n.clicks) < 4 or not n.valid:
                totals["incomplete"] += 1
            elif any(links(x, 1) for x in (p, c, n)):
                totals["double"] += 1
            elif any(match(a.gaps, x.gaps) for x in (p, c, n)):
                totals["same_shape"] += 1
            else:
                strict = bool({v.tag for v in links(a, 1)} & {v.tag for v in links(c, 0)})
                cases.append(Case(p, c, a, n, k, strict))
                totals["scored"] += 1
    return cases, totals


def disjoint(cases):
    seen = set()
    for row in cases:
        calls = set(row[:4])
        if not (seen & calls):
            seen |= calls
            yield row


def average(cases):
    bydate = defaultdict(list)
    for r in cases:
        bydate[r.c.day].append(r.scores())
    daily = {d: tuple(map(mean, zip(*rows))) for d, rows in bydate.items()}
    return tuple(map(mean, zip(*daily.values())))


def right_slope(rows):
    # The right derivative of |target - baseline - stretch| at zero.
    byday = defaultdict(list)
    for r in rows:
        k = r.k-2
        x, y, z = (u.gaps[k] for u in (r.p, r.c, r.n))
        byday[r.c.day].append((1 if 2*z <= x+y else -1, 1 if z <= y else -1))
    daily = [list(map(mean, zip(*v))) for v in byday.values()]
    return list(map(mean, zip(*daily)))


def report(label, rows):
    print(label, len(rows), len({r.c.day for r in rows}),
          *[f"{v:+.6f}" for v in average(rows)])


def run(data, name, primary, details):
    cases, totals = select(data, primary)
    print(name, dict(totals))
    print("sample cases dates mean last right other prior (ms saved)")
    report("all", cases)
    print(name, "post hoc slopes mean, last", right_slope(cases))
    days = sorted({c.day for c in data if primary(c)})
    for d in days:
        report(d, [r for r in cases if r.c.day == d])
        if any(r.c.day == d for r in cases):
            report("omit_"+d, [r for r in cases if r.c.day != d])
    report("disjoint", list(disjoint(cases)))
    report("two_views", [r for r in cases if r.strict])
    shifted, _ = select(data, primary, shift=50)
    report("shift50", shifted)
    exposed = {r.c for r in cases}
    report("shift50_common", [r for r in shifted if r.c in exposed])
    if details:
        for r in cases:
            print("CASE", name, r.c.day, r.c.rec, *(v.row for v in r[:4]), r.k,
                  int(r.strict), *(f"{g:.6f}" for g in r.scores()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "may", "extra"):
        cli.add_argument(key, type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    calls = list(read(args.source, args.may, args.extra))
    dev_days = {c.day for c in calls if c.tag in DEV}
    later = {d: min(r.tag for r in calls if r.day == d)
             for d in {r.day for r in calls} if d not in dev_days and d < "2018"}
    omitted = {f"sw140b_Coda_{i}" for i in EXTRA}
    run(calls, "dev", lambda c: c.tag in DEV, args.details)
    run(calls, "replay", lambda c: later.get(c.day) == c.tag, args.details)
    run(calls, "may", lambda c: c.day >= "2018" and c.rec not in omitted, args.details)

    # Post hoc attribution audit. Require whole series before the
    # conservative cutoffs from listener.py wherever a flag is available.
    flags = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
             "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119b": 31620}

    def safe(c):
        return c.tag not in flags or c.clicks[-1] < ns(flags[c.tag]-30)

    def check_subset(name, primary, keep, completed=False):
        # Remove whole cases after selection. Never bridge over a rejected row.
        rows = select(calls, primary)[0]
        if completed:
            print("A continues past C", sum(r.a.clicks[-1] > r.c.clicks[-1] for r in rows))
        kept = [r for r in rows if all(keep(c) for c in r[:4])
                and (not completed or r.a.clicks[-1] <= r.c.clicks[-1])]
        print(name, "excluded centers", [(r.c.rec, r.c.row) for r in rows if r not in kept])
        report(name, kept)
        print(name, 'post hoc slopes mean, last', right_slope(kept))
        for day in sorted({r.c.day for r in kept}):
            report(name+"_omit_"+day, [r for r in kept if r.c.day != day])
        if args.details:
            for r in kept:
                print("CASE", name, r.c.day, r.c.rec, *(v.row for v in r[:4]), r.k,
                      int(r.strict), *(f"{g:.6f}" for g in r.scores()))

    check_subset("dev_screen", lambda c: c.tag in DEV, safe)
    check_subset("dev_complete", lambda c: c.tag in DEV, safe, completed=True)
    check_subset("may_screen", lambda c: c.day >= "2018" and c.rec not in omitted,
                 lambda c: c.rec not in ("sw140b_Coda_27", "sw143a_Coda_8"))
