"""T02 #1703. Time B2 at A1 and at an equally old point in another B opening."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, product
from pathlib import Path
from statistics import median
from typing import NamedTuple

import xlrd

MS = 10**6
S = 1000 * MS
STEP = 10 * MS
CSV = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
EXCLUDE = {"140b": {7, 8, 27, 28, 30, 31, 33, 36, 38}, "143a": {8}}
# Keys are deployment day-of-year, unique across these years. See plan for ISO dates.
PANELS = {
    "primary": ["106a", "114b", "119a", "061b", "078a", "085a", "090a"],
    "later": ["097a", "100b", "103a", "115b", "133a", "134a"],
    "may": ["140a", "140b", "143a"],
}
JOIN = {"100": "097", "134": "133", "143": "140"}


class Call(NamedTuple):
    tag: str
    record: str
    line: int
    focal: bool
    marks: tuple

    @property
    def t(self):
        return self.marks[0]

    @property
    def gap(self):
        return self.marks[1] - self.t if len(self.marks) > 1 else None


def ns(seconds):
    return round(Decimal(str(seconds)) * S)


def read(root):
    manifest = Path(__file__).resolve().parents[1]
    pins = {k: v for v, k in (s.split() for s in (manifest / "inputs.sha256").read_text().splitlines())}
    may = [k for k in (manifest / "launch-files.txt").read_text().splitlines() if k.startswith("S04/")]
    if len(may) != 27:
        raise ValueError("Check May inventory")
    for key in [CSV, *may]:
        if hashlib.sha256((root / key).read_bytes()).hexdigest() != pins[key]:
            raise ValueError(f"Digest mismatch: {key}")
    counts = Counter()
    with (root / CSV).open(newline="", encoding="utf-8") as file:
        for i, row in enumerate(csv.DictReader(file), 2):
            tag = row["Tag"][2:]
            counts["S19A rows"] += 1
            if row["Focal"] == "":
                counts["blank focal"] += 1
                continue
            if row["Focal"] not in ("1.0", "0.0"):
                raise ValueError(f"Unknown role at {i}")
            n = int(row["nClicks"])
            gaps = [ns(row[f"ICI{k}"]) for k in range(1, 41)]
            times = tuple(accumulate([ns(row["TsTo"])] + [g for g in gaps if g > 0][:n-1]))
            counts["short vectors"] += len(times) != n
            yield Call(tag, row["REC"], i, row["Focal"] == "1.0", times)
    for key in may:
        name = Path(key).stem
        tag, number = name[2:6], int(name.split("_")[-1])
        sheet = xlrd.open_workbook(str(root / key)).sheet_by_name("Sheet1")
        counts["S04 rows"] += sheet.nrows - 1
        if number in EXCLUDE.get(tag, ()):
            counts["excluded May rows"] += sheet.nrows - 1
            continue
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = tuple(ns(x) for x in row[4:] if x != "")
            if not times or row[1] not in (0, 1) or any(x >= y for x, y in zip(times, times[1:])):
                raise ValueError(f"Check {name} row {i+1}")
            yield Call(tag, name, i + 1, row[1] == 1, times)
    print("verified 28/28", dict(counts))


class Opening(NamedTuple):
    b: Call
    pace: float
    recent_a: int
    recent_b: int


def openings(rows, flow):
    """Features known by t+2 ms. Treat A and B as annotation classes."""
    for b in rows:
        if not b.focal:
            continue
        past = [r for r in rows if b.t - 30*S <= r.t < b.t]
        own = [r for r in past if r.focal][-3:]
        if not own:
            flow["no history"] += 1
        elif any(r.gap is None or r.marks[1] >= b.t for r in own):
            flow["unclear history"] += 1
        elif any(abs(t - b.t) <= 2*MS for r in rows if r != b for t in r.marks):
            flow["close B1"] += 1
        else:
            recent = Counter(r.focal for r in past if r.t >= b.t - 5*S)
            yield Opening(b, median(r.gap for r in own), recent[False], recent[True])


def distance(x, y):
    return (abs(x.recent_a - y.recent_a) + abs(x.recent_b - y.recent_b),
            abs(x.pace - y.pace), abs(x.b.t - y.b.t), y.b.line)


def still_waiting(b, age):
    return b.gap is None or b.gap > age


def matches(rows, flow, earlier=False):
    rows = sorted(rows, key=lambda r: (r.t, r.line))
    pool = list(openings(rows, flow))
    for x in pool:
        later = [r for r in rows if x.b.t < r.t <= x.b.t + 500*MS and not r.focal]
        if not later:
            flow["no A by 500"] += 1
            continue
        a = later[0]
        age = a.t - x.b.t
        if age < 25*MS:
            flow["early A"] += 1
        elif len(later) > 1 and later[1].t == a.t:
            flow["tied A"] += 1
        elif any(r.focal and x.b.t < r.t <= a.t for r in rows):
            flow["another B"] += 1
        elif not still_waiting(x.b, age):
            flow["B2 by A1"] += 1
        else:
            # At the control's own deadline there must be no new A or B.
            controls = (y for y in pool if y != x and abs(y.b.t - x.b.t) <= 60*S
                        and (not earlier or y.b.t < x.b.t)
                        and 5*max(x.pace, y.pace) <= 6*min(x.pace, y.pace)
                        and still_waiting(y.b, age)
                        and not any(y.b.t < r.t <= y.b.t + age for r in rows))
            y = min(controls, key=lambda c: distance(x, c), default=None)
            if y is None:
                flow["unmatched"] += 1
            elif x.b.gap is None or y.b.gap is None:
                flow["missing pair"] += 1
            else:
                flow["scored"] += 1
            yield x, a, y


def duplicate(b, calls):
    if len(b.marks) < 4:
        return False

    def gaps(r):
        return [v-u for u, v in zip(r.marks, r.marks[1:])]

    return any(c.focal and b.tag != c.tag and b.tag[:3] == c.tag[:3]
               and len(b.marks) == len(c.marks)
               and all(abs(u-v) <= 2*MS for u, v in zip(gaps(c), gaps(b))) for c in calls)


def audit(x, a, y, rows, calls):
    for role, r, k in (("A1", a, 0), ("B2", x.b, 1), ("control2", y.b, 1)):
        if any(abs(u-r.marks[k]) <= 2*MS for c in rows if c != r for u in c.marks):
            yield role
    if a.gap is not None and abs(a.gap - x.b.gap) <= 2*MS:
        yield "same-gap"
    if duplicate(x.b, calls) or duplicate(y.b, calls):
        yield "double-credit"


def errors(x, age):
    estimate = max(x.pace, age)
    return abs(x.b.gap - estimate), abs(x.b.gap - estimate - STEP)


class Pair(NamedTuple):
    x: Opening
    a: Call
    y: Opening
    flags: tuple

    @property
    def age(self):
        return self.a.t - self.x.b.t

    @property
    def group(self):
        day = self.a.tag[:3]
        return JOIN.get(day, day)

    @property
    def overdue(self):
        return self.age >= min(self.x.pace, self.y.pace)

    def measures(self):
        h, d = errors(self.x, self.age)
        c, f = errors(self.y, self.age)
        return (h, d, h-d, c, f, c-f, (h-d)-(c-f), self.x.pace-self.y.pace,
                self.x.recent_a-self.y.recent_a, self.x.recent_b-self.y.recent_b)


def means(rows):
    # Half-nanosecond medians are exact in binary. Retain exact ties in the sign test.
    return tuple(sum(map(Fraction, col)) / len(col) for col in zip(*rows))


def grouped(pairs):
    groups = defaultdict(list)
    for p in pairs:
        groups[p.group].append(p.measures())
    return {g: means(m) for g, m in groups.items()}


def show(name, pairs):
    groups = grouped(pairs)
    if not groups:
        print(name, "n=0")
        return
    v = means(groups.values())

    def signs(k):
        counts = Counter((p.measures()[k] > 0) - (p.measures()[k] < 0) for p in pairs)
        return "/".join(str(counts[i]) for i in (1, 0, -1))

    print(name, f"n={len(pairs)} groups={len(groups)}",
          *(f"{float(x / MS):.4f}" for x in v[:8]),
          *(f"{float(x):.3f}" for x in v[8:]), signs(2), signs(5), signs(6))


def summary(name, pairs):
    print(name, "n groups history delay gain shamHistory shamDelay shamGain contrast",
          "paceDiff recentAdiff recentBdiff win/tie/loss(real sham contrast)")
    show("all", pairs)
    print("records with pairs", len({p.a.record for p in pairs}),
          "exact activity matches", sum(p.x[2:] == p.y[2:] for p in pairs),
          "real due", sum(p.age >= p.x.pace for p in pairs),
          "control due", sum(p.age >= p.y.pace for p in pairs))
    for day in sorted({p.a.tag[:3] for p in pairs}):
        show(day, [p for p in pairs if p.a.tag[:3] == day])
    for group in grouped(pairs):
        show("omit " + group, [p for p in pairs if p.group != group])
    show("overdue", [p for p in pairs if p.overdue])
    show("before due", [p for p in pairs if not p.overdue])
    show("screened", [p for p in pairs if not p.flags])
    show("both", [p for p in pairs if not p.overdue and not p.flags])
    print("screen flags", dict(Counter(f for p in pairs for f in p.flags)))
    used, disjoint = set(), []
    for p in sorted(pairs, key=lambda p: (p.a.record, p.x.b.t, p.x.b.line)):
        if not used.intersection((p.x.b, p.y.b)):
            used.update((p.x.b, p.y.b))
            disjoint.append(p)
    show("disjoint", disjoint)
    print("distinct controls", len({p.y.b for p in pairs}), "distinct B rows",
          len({b for p in pairs for b in (p.x.b, p.y.b)}))
    ds = [m[6] for m in grouped(pairs).values()]
    if ds:
        tail = sum(sum(s*d for s, d in zip(signs, ds)) >= sum(ds)
                   for signs in product((-1, 1), repeat=len(ds)))
        print("sign tail", tail, "/", 2**len(ds))


def run(root, details):
    calls = list(read(root))
    for tag in sorted({r.tag for r in calls}):
        view = [r for r in calls if r.tag == tag]
        print("view", tag, len({r.record for r in view}), "records", len(view),
              "starts", sum(r.focal for r in view), "B", sum(len(r.marks) for r in view), "marks")
    for name, tags in PANELS.items():
        pairs, prior, total = [], [], Counter()
        for tag in tags:
            flow = Counter()
            records = defaultdict(list)
            for r in calls:
                if r.tag == tag:
                    records[r.record].append(r)
            for rec, rows in records.items():
                for x, a, y in matches(rows, Counter(), earlier=True):
                    if y and x.b.gap is not None and y.b.gap is not None:
                        prior.append(Pair(x, a, y, ()))
                for x, a, y in matches(rows, flow):
                    if y is None or x.b.gap is None or y.b.gap is None:
                        if details:
                            real = errors(x, a.t - x.b.t) if x.b.gap is not None else ()
                            print("unscored", rec, x.b.line, a.line, y.b.line if y else "-",
                                  "real errors ms", *(u/MS for u in real),
                                  "missing B2", x.b.gap is None, bool(y and y.b.gap is None))
                        continue
                    p = Pair(x, a, y, tuple(audit(x, a, y, rows, calls)))
                    pairs.append(p)
                    if details:
                        print("case", rec, x.b.line, a.line, y.b.line, "age", p.age/MS,
                              "pace", x.pace/MS, y.pace/MS, "B2", x.b.gap/MS, y.b.gap/MS,
                              "error/gain", *(u/MS for u in p.measures()[:7]), *p.flags)
            assert sum(flow.values()) == sum(r.focal for r in calls if r.tag == tag)
            print("flow", tag, dict(flow))
            total.update(flow)
        views = [r for r in calls if r.tag in tags]
        print(name, "starts", len(views), "marks", sum(len(r.marks) for r in views),
              "records", len({(r.tag, r.record) for r in views}),
              "B", sum(total.values()), dict(total))
        summary(name, pairs)
        show("earlier controls", prior)
        show("earlier completed", [p for p in prior if p.y.b.marks[1] < p.x.b.t])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true", help="print every issued forecast and miss")
    args = parser.parse_args()
    run(args.root, args.details)
