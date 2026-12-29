"""T-4402. Pooled triples and directed interior edges of alternating chains."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import pairwise, product
from pathlib import Path
from statistics import mean
import csv

HERE = Path(__file__).resolve().parent
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTRY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
VARIANTS = ("main", "no_cap", "two_seconds", "no_missed", "no_late_date",
            "restore", "no_link", "one_per_role")


def table(path, digest, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Expected SHA-256 {digest}")
    return csv.DictReader(StringIO(data.decode("utf-8-sig"), newline=""))


@dataclass(frozen=True)
class Call:
    line: int
    day: date
    tag: str
    where: tuple
    at: Q
    role: int | None
    local: str
    n: int
    stop: Q | None


def call(i, row):
    field = row["Date"].strip().replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    d, m, y = map(int, field.split("-"))
    start = Q(row["TsTo"])
    label = Q(row["Focal"].strip() or -1)
    role = int(label) if label in (0, 1) else None
    count, duration = Q(row["nClicks"] or 0), Q(row["Duration"] or 0)
    end = None
    if 3 <= count <= 41 and count.denominator == 1 and duration > 0:
        gaps = [Q(row[f"ICI{k}"] or 0) for k in range(1, int(count))]
        if min(gaps) >= Q(15, 1000):
            end = start + max(duration, sum(gaps))
    return Call(i, date(y, m, d), row["Tag"].strip(), (row["REC"].strip(), row["Bout"].strip()),
                start, role, row["Whale"].strip(), int(count), end)


class Sample:
    def __init__(self, path):
        rows = {i: call(i, row) for i, row in enumerate(table(path, DIGEST), 2)}
        assert len(rows) == 3933
        pair_file = HERE.parents[1]/"tools"/"coda-pairs.csv"
        links = [r for r in table(pair_file, REGISTRY, True) if r["table"] == "S19A"]
        assert len(links) == 461
        self.linked, self.disputed = set(), set()
        for r in links:
            i, j = int(r["line"]), int(r["other_line"])
            assert rows[i].day == rows[j].day and rows[i].tag != rows[j].tag
            assert rows[i].tag == r["tag"].strip() and rows[j].tag == r["other_tag"].strip()
            self.linked.update([i, j])
            if int(r["part"]) or rows[i].role == rows[j].role == 1:
                self.disputed.update([i, j])
        counts = defaultdict(Counter)
        credits = defaultdict(Counter)
        for x in rows.values():
            counts[x.day][x.tag] += 1
            credits[x.tag]["W"] += x.role == 1
            if x.at >= 30625:
                credits[x.tag][x.role] += 1
        late, = [tag for tag, c in credits.items() if (c["W"], c[1], c[0]) == (50, 25, 34)]
        self.late = {x.line for x in rows.values() if x.tag == late and x.at >= 30625 and x.role == 1}
        assert len(self.late) == 25
        self.problem, = {rows[i].day for i in self.late}
        self.days = sorted(counts)
        assert len(self.days) == 14
        chosen = {d: min(t, key=lambda a: (-t[a], a)) for d, t in counts.items()}
        self.raw = {d: sorted((x for x in rows.values() if x.day == d and x.tag == chosen[d]),
                              key=lambda x: (x.at, x.line)) for d in self.days}
        self.secondary = len(rows)-sum(map(len, self.raw.values()))
        self.group = {}
        for i, d in enumerate(self.days):
            self.group[d] = (self.group[self.days[i-1]] if i and (d-self.days[i-1]).days == 1 else i)

    def cut(self, x, freq, variant):
        y, k = x.day.year, x.day.timetuple().tm_yday
        if y == 2015 and k in (78, 91):
            return "clock"
        if variant == "no_missed" and y == 2015 and k == 61:
            return "missed"
        if variant == "no_late_date" and x.day == self.problem:
            return "late_date"
        if variant != "restore" and x.line in self.late:
            return "late"
        if x.line in (self.linked if variant == "no_link" else self.disputed):
            return "link"
        if x.role is None or not all(x.where):
            return "label"
        if x.stop is None:
            return "invalid"
        if freq[x.at] > 1:
            return "tie"
        return None

    def chains(self, variant):
        assert variant in VARIANTS
        lost = Counter(secondary=self.secondary)
        cap = {"no_cap": None, "two_seconds": 2}.get(variant, 5)
        runs = []
        for d in self.days:
            current = []
            freq = Counter(x.at for x in self.raw[d])
            for x in self.raw[d]:
                why = self.cut(x, freq, variant)
                if why:
                    current = []
                    lost[why] += 1
                    continue
                if current:
                    last = current[-1]
                    gap = x.at-last.stop
                    if (last.where != x.where or last.role == x.role or gap <= Q(1, 1000)
                            or (cap is not None and gap > cap)):
                        current = []
                if not current:
                    runs.append(current)
                current.append(x)
        if variant == "one_per_role":
            def accept(run):
                pairs = {(x.role, x.local) for x in run}
                return all(x.local for x in run) and len(pairs) == len({x.role for x in run})
            lost["local"] = sum(len(run) for run in runs if not accept(run))
            runs = [r for r in runs if accept(r)]
        assert sum(map(len, runs))+lost.total() == 3933
        return runs, lost


def matches(run):
    return [int(x.n == y.n) for x, y in pairwise(run)]


def interior(run):
    """O to W less W to O. The first and last edges do not enter."""
    by_target = ([], [])
    for i, match in enumerate(matches(run)[1:-1], 2):
        by_target[run[i].role].append(match)
    return Q(sum(by_target[1]), len(by_target[1])) - Q(sum(by_target[0]), len(by_target[0]))


def totals(runs):
    out = Counter()
    for r in runs:
        out.update(rows=len(r), chains=1, edges=len(r)-1,
                   long=int(len(r) >= 5), active=int(len(r) >= 3))
        if len(r) < 3:
            continue
        m = matches(r)
        out.update(triples=len(r)-2, lost=len(r)-3, boundary=m[-1]-m[0])
        for i, (left, right) in enumerate(pairwise(m), 1):
            center = r[i].role
            out[center] += right-left
            out["after"] += right
            out["before"] += left
    assert out["boundary"] == out[0]+out[1] == out["after"]-out["before"]
    assert out["lost"] == out["triples"]-out["active"]
    return out


def reversals(values):
    if not values:
        return None, None
    actual = abs(sum(values))
    extreme = sum(abs(sum(t*s for t, s in zip(values, signs, strict=True))) >= actual
                  for signs in product([-1, 1], repeat=len(values)))
    active = sum(x != 0 for x in values)
    return Q(extreme, 2**len(values)), Q(1, 2**max(0, active-1))


def fmt(v):
    return "NA" if v is None else f"{float(v):+.6f}"


def report(s, runs):
    summary = totals(runs)
    print("rows runs edges active long triples lost before after O W boundary")
    print(*(summary[k] for k in ("rows", "chains", "edges", "active", "long", "triples",
                                  "lost", "before", "after", 0, 1, "boundary")))
    print("rank rows triples lost boundary interior_runs interior_mean leave_date_out")
    by_day = {d: [r for r in runs if r[0].day == d] for d in s.days}
    effect = {}
    blocks = defaultdict(Q)
    for d, daily in by_day.items():
        scores = [interior(r) for r in daily if len(r) >= 5]
        if scores:
            effect[d] = mean(scores)
            blocks[s.group[d]] += effect[d]
    for i, d in enumerate(s.days, 1):
        a = totals(by_day[d])
        other = [v for k, v in effect.items() if k != d]
        leave = mean(other) if d in effect and other else None
        print(i, a["rows"], a["triples"], a["lost"], a["boundary"], a["long"],
              fmt(effect.get(d)), fmt(leave))
    print("interior dates / equal-date estimate", len(effect), fmt(mean(effect.values()) if effect else None))
    for label, grouped in (("date", effect), ("consecutive", blocks)):
        print(label, "groups, nonzero, tail, floor", len(grouped), sum(v != 0 for v in grouped.values()),
              *reversals(list(grouped.values())))

    def share(a):
        return Q(a["lost"], a["triples"]) if a["triples"] else None
    big = max(s.days, key=lambda d: totals(by_day[d])["triples"])
    smaller = totals([r for r in runs if r[0].day != big])
    print("drop rank, triples left", 1+s.days.index(big), smaller["triples"])
    rates = share(summary), share(smaller)
    print("cancelled shares full and smaller", *rates, *map(fmt, rates))
    if None in rates:
        print("insufficient triples")
    else:
        print("both exceed half", min(rates) > Q(1, 2))


def main():
    parser = ArgumentParser()
    parser.add_argument("s19a", type=Path)
    if not __debug__:
        raise RuntimeError("Enable assertions")
    sample = Sample(parser.parse_args().s19a)
    print("dates", len(sample.days), "registered links", 461)
    for variant in VARIANTS:
        runs, lost = sample.chains(variant)
        print("\n"+variant, "losses", *[f"{k}={v}" for k, v in sorted(lost.items())])
        report(sample, runs)


if __name__ == "__main__":
    main()
