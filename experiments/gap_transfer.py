"""T-387. Transfer a frozen gap rule and bound its worst-date gain."""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, groupby, pairwise, permutations
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import xlrd

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "106a 114b 119b 061b 078a 085a 090a".split()
TEST = "103a 140b 143a".split()
MS = 10**6
CAP = 500*MS


class Call(NamedTuple):
    rec: str
    row: int
    focal: bool
    t: tuple

    @property
    def gaps(self):
        return tuple(y-x for x, y in pairwise(self.t[:4]))

    @property
    def ratio(self):
        x, y, z = self.gaps
        return min(F(2), max(F(1, 4), F(2*z, x+y)))


def load(path, folder):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected original S19A")
    calls = defaultdict(list)
    with path.open(encoding="utf8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"][2:5] not in {k[:3] for k in DEV+["103a"]}:
                continue
            gaps = []
            for j in range(1, min(41, int(float(r["nClicks"])))):
                v = round(float(r[f"ICI{j}"])*10**9)
                if v <= 0:
                    break
                gaps.append(v)
            ts = tuple(accumulate(gaps, initial=round(float(r["TsTo"])*10**9)))
            assert r["REC"][:6] == r["Tag"] and (r["Whale"] == "1") == (float(r["Focal"]) == 1)
            calls[r["Tag"][2:]].append(Call(r["REC"], i, r["Whale"] == "1", ts))
    pins = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf8")
    for line in pins.splitlines():
        digest, name = line.split(maxsplit=1)
        if not name.startswith("S04/"):
            continue
        file = folder/Path(name).name
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        if file.stem in ("sw140b_Coda_27", "sw143a_Coda_8") or not set(
                sheet.col_values(1, 1)) <= {0, 1}:
            print("omit", file.stem, sheet.nrows-1)
            continue
        for i in range(1, sheet.nrows):
            ts = []
            for value in sheet.row_values(i)[4:]:
                if value == "":
                    break
                t = round(value*10**9)
                if ts and ts[-1] >= t:
                    break
                ts.append(t)
            assert ts
            calls[file.stem[2:6]].append(Call(file.stem, i+1, sheet.cell_value(i, 1) == 1, tuple(ts)))
    return calls


class Test(NamedTuple):
    tag: str
    b: Call
    a: Call
    lead: int
    clear: bool
    base: int
    historical: F

    @property
    def target(self):
        return min(CAP, self.b.gaps[2])

    def slope(self, ratio):
        return F(sum(self.b.gaps[:2]), 2)*ratio-self.base

    def error(self, ratio=None):
        p = self.base if ratio is None else min(CAP, self.base+self.slope(ratio)/4)
        return F(abs(p-self.target), MS)


def select(data, tag, pool=None):
    training = pool is None
    rivals = [c.gaps[:2] for k in data if k != tag and k[:3] == tag[:3]
              for c in data[k] if c.focal and len(c.t) >= 3]
    counts = Counter()
    rows = []
    for rec, calls in groupby(sorted(data[tag]), key=lambda c: c.rec):
        calls = list(calls)
        marks = [(t, c.row) for c in calls for t in c.t]

        def clash(c, prefix, by):
            return any(i != c.row and t <= by and abs(t-u) <= 2*MS
                       for u in c.t[:prefix] for t, i in marks)

        for b in calls:
            if not b.focal:
                continue
            counts["focal"] += 1
            if len(b.t) < 3:
                counts["short"] += 1
                continue
            x, y = b.gaps[:2]
            if any(max(abs(x-u), abs(y-v)) <= 2*MS for u, v in rivals):
                counts["dispute"] += 1
                continue
            if clash(b, 3, b.t[2]):
                counts["collision"] += 1
                continue
            if training:
                if len(b.t) >= 4:
                    rows.append(b)
                continue
            cues = sorted((b.t[0]-a.t[0], a) for a in calls
                          if not a.focal and 0 < b.t[0]-a.t[0] <= 3000*MS)
            if not cues:
                counts["no A"] += 1
                continue
            lag, a = cues[0]
            if lag <= 2*MS or (len(cues) > 1 and cues[1][0] == lag):
                counts["ambiguous"] += 1
                continue
            if len(b.t) < 4:
                counts["missing"] += 1
                continue
            lead = -1
            if len(a.t) < 4:
                counts["short A"] += 1
            elif a.t[3] > b.t[2]:
                counts["late"] += 1
            elif clash(a, 4, b.t[2]):
                counts["A collision"] += 1
            else:
                lead = b.t[2]-a.t[3]
                counts["update" if lead >= 20*MS else "guard"] += 1
            peers = sorted(pool, key=lambda c: (abs(x-c.gaps[0])+abs(y-c.gaps[1]), c.row))[:25]
            p = min(CAP, median(c.gaps[2] for c in peers))
            clear = not any(i != b.row and abs(t-b.t[3]) <= 2*MS for t, i in marks)
            rows.append(Test(tag, b, a, lead, clear, p, median(c.ratio for c in peers)))
    print("screen", tag, len(data[tag]), len(rows), dict(counts))
    return rows


def evaluate(tag, rows, guard=20, details=False):
    groups = defaultdict(list)
    for r in rows:
        if r.lead >= guard*MS:
            groups[r.b.rec].append(r)
    errors = []
    for r in rows:
        e = u = h = rot = r.error()
        if r.lead >= guard*MS:
            u = r.error(r.a.ratio)
            h = r.error(r.historical)
            alternatives = [r.error(v.a.ratio) for v in groups[r.b.rec] if v != r]
            rot = mean(alternatives) if alternatives else u
        errors.append((e, u, h, rot))
        if details:
            print("case", r.b.rec, r.b.row, r.a.row, r.lead/MS if r.lead >= 0 else "-",
                  int(r.clear), r.target/MS, r.base/MS, *map(float, errors[-1]))
    avg = tuple(map(mean, zip(*errors)))
    active = [r for g in groups.values() for r in g]
    print("score", tag, guard, len(rows), len(active), len({r.a for r in active}),
          sum(len(g) == 1 for g in groups.values()), sum(e > u for e, u, *_ in errors),
          sum(e < u for e, u, *_ in errors), *map(float, avg))
    return avg


def specificity(tag, rows):
    active = [r for r in rows if r.lead >= 20*MS]
    fixed = sum(r.error() for r in rows if r.lead < 20*MS)
    others = [mean(r.error(v.a.ratio) for v in active if v != r) for r in active]
    print("controls", tag, float((fixed+sum(others))/len(rows)),
          float((fixed+sum(r.error(F(1)) for r in active))/len(rows)))
    if tag == "103a":
        observed = sum(r.error(r.a.ratio) for r in active)
        totals = []
        wins = 0
        for order in permutations(active):
            losses = [r.error(v.a.ratio) for r, v in zip(active, order)]
            totals.append(sum(losses))
            wins += all(e < r.error() for e, r in zip(losses, active))
        print("assignments", len(totals), sum(t <= observed for t in totals), wins,
              float((fixed+min(totals))/len(rows)), float((fixed+max(totals))/len(rows)))


def bound(samples):
    # Each date gain is linear between successive knots. Its lower
    # envelope can also peak where two dates cross inside a segment.
    rows = sorted((r for day in samples for r in day if r.lead >= 0),
                  key=lambda r: -r.lead)
    knots = {F(0), F(1)}
    for r in rows:
        d = r.slope(r.a.ratio)
        for v in (r.target, CAP):
            if d and 0 < (w := (v-r.base)/d) < 1:
                knots.add(w)
    grid = sorted(knots)
    curves = [[F(0)]*len(grid) for day in samples]
    best = average = (F(0), F(0), 0)
    separate = [F(0)]*len(samples)
    for lead, same in groupby(rows, key=lambda r: r.lead):
        for r in same:
            j = TEST.index(r.tag)
            d = r.slope(r.a.ratio)
            for i, w in enumerate(grid):
                new = min(CAP, r.base+w*d)
                curves[j][i] += (r.error()-F(abs(new-r.target), MS))/len(samples[j])
        for j, curve in enumerate(curves):
            separate[j] = max(separate[j], max(curve))
        for i, point in enumerate(zip(*curves)):
            best = max(best, (min(point), grid[i], lead))
            average = max(average, (mean(point), grid[i], lead))
            if i == 0:
                continue
            left = [c[i-1] for c in curves]
            for j, k in combinations(range(len(samples)), 2):
                a, b = left[j]-left[k], point[j]-point[k]
                if a*b < 0:
                    f = a/(a-b)
                    w = grid[i-1]+f*(grid[i]-grid[i-1])
                    gain = min(x+f*(y-x) for x, y in zip(left, point))
                    best = max(best, (gain, w, lead))
    print("grid", len({r.lead for r in rows})+1, len(grid))
    print("separate", *map(float, separate))
    for name, (gain, w, lead) in (("worst", best), ("mean", average)):
        print(name, float(gain), float(w), lead/MS)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("roles", type=Path)
    p.add_argument("may", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    data = load(args.roles, args.may)
    train = [c for tag in DEV for c in select(data, tag)]
    assert len(train) == 849
    samples = [select(data, tag, train) for tag in TEST]
    alt = select(data, "140a", train)
    for guard in (20, 0, 50, 100, 200):
        daily = [evaluate(tag, rows, guard, args.details and guard == 20)
                 for tag, rows in zip(TEST, samples)]
        print("overall", guard, *(float(mean(x)) for x in zip(*daily)))
        if guard == 20:
            for i, tag in enumerate(TEST):
                print("drop", tag, *(float(mean(x)) for x in zip(*(daily[:i]+daily[i+1:]))))
            clear = [evaluate(tag+"-clear", [r for r in rows if r.clear])
                     for tag, rows in zip(TEST, samples)]
            print("clear", *(float(mean(x)) for x in zip(*clear)))
            if alt:
                other = evaluate("140a", alt)
                print("alternate", *(float(mean(x)) for x in zip(daily[0], other, daily[2])))
    bound(samples)
    for tag, rows in zip(TEST, samples):
        specificity(tag, rows)
