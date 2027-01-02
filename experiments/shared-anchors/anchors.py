"""Independent window selection and two-tag repair counts."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from frontier import A, B, BOTH, Run, control, erase, frontier, total

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTRY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
VARIANTS = "main usual restore omit_day no_conflict start_order no_overlap".split()


def read(path, digest, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError("Check file revision")
    return DictReader(StringIO(data.decode("utf-8-sig"), newline=""))


@dataclass(frozen=True)
class Mark:
    line: int
    day: date
    tag: str
    where: tuple
    t: Q
    end: Q | None
    bit: Q


def parse(i, row):
    field = row["Date"].strip().replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    d, m, y = map(int, field.split("-"))
    t, n, span = Q(row["TsTo"]), Q(row["nClicks"] or 0), Q(row["Duration"] or 0)
    end = None
    if 3 <= n <= 41 and n.denominator == 1 and span > 0:
        gaps = [Q(row[f"ICI{k}"] or 0) for k in range(1, int(n))]
        if min(gaps) >= Q(15, 1000):
            end = t+max(span, sum(gaps))
    return Mark(i, date(y, m, d), row["Tag"].strip(),
                (row["REC"].strip(), row["Bout"].strip()), t, end, Q(row["Focal"].strip() or -1))


@dataclass(frozen=True)
class Link:
    i: int
    j: int
    clean: bool
    usual: bool


class Sample:
    def __init__(self, path):
        self.rows = {i: parse(i, r) for i, r in enumerate(read(path, DIGEST), 2)}
        assert len(self.rows) == 3933
        self.days = sorted({r.day for r in self.rows.values()})
        assert len(self.days) == 14
        self.lists = defaultdict(list)
        count = defaultdict(Counter)
        self.starts = Counter((r.day, r.tag, r.t) for r in self.rows.values())
        for r in self.rows.values():
            self.lists[r.day, r.tag].append(r)
            count[r.tag]["all"] += r.bit == 1
            if r.t >= 30625:
                count[r.tag][r.bit] += 1
        suspect, = [k for k, c in count.items() if (c["all"], c[1], c[0]) == (50, 25, 34)]
        self.late = {r.line for r in self.rows.values()
                     if r.tag == suspect and r.t >= 30625 and r.bit == 1}
        self.pos = {}
        for v in self.lists.values():
            v.sort(key=lambda r: (r.t, r.line))
            self.pos.update({r.line: i for i, r in enumerate(v)})
        self.by = defaultdict(list)
        for link in read(HERE.parents[1]/"tools"/"coda-pairs.csv", REGISTRY, True):
            if link["table"] != "S19A":
                continue
            r, s = self.rows[int(link["line"])], self.rows[int(link["other_line"])]
            assert r.day == s.day and r.tag != s.tag
            assert (r.tag, s.tag) == (link["tag"].strip(), link["other_tag"].strip())
            a, b = sorted([r, s], key=lambda x: x.tag)
            ok = not (int(link["part"]) or link["click_twice"].strip())
            self.by[a.day, a.tag, b.tag].append(Link(a.line, b.line, ok, bool(int(link["usual_rule"]))))
        assert sum(map(len, self.by.values())) == 461

    def valid(self, line, mode):
        r = self.rows[line]
        ordinal = r.day.timetuple().tm_yday
        return (r.end is not None and r.bit in (0, 1) and all(r.where)
                and self.starts[r.day, r.tag, r.t] == 1
                and (mode == "restore" or line not in self.late)
                and not (r.day.year == 2015 and
                         ((mode != "clock_days" and ordinal in (78, 91)) or (mode == "omit_day" and ordinal == 61))))

    def choose(self, mode, audit):
        """Keep all registry endpoints in the lists, including damaged ones."""
        best = {}
        for key, links in sorted(self.by.items()):
            day, _, _ = key
            degree = Counter(k for x in links for k in (x.i, x.j))
            good = {x for x in links if degree[x.i] == degree[x.j] == 1 and x.clean
                    and (mode != "usual" or x.usual)
                    and self.valid(x.i, mode) and self.valid(x.j, mode)}
            audit["all_usable_links"] += len(good)
            if day not in best or len(good) > len(best[day][1]):
                best[day] = key, good
        return best

    def window(self, day, a, b, x, y):
        return [self.lists[day, tag][self.pos[u]:self.pos[v]+1]
                for tag, u, v in [(a, x.i, y.i), (b, x.j, y.j)]]

    def exclude(self, sides, mode):
        if not all(self.valid(r.line, mode) for v in sides for r in v):
            return "interior_invalid"
        if any(len({r.where for r in v}) > 1 for v in sides):
            return "record_or_bout"
        if mode != "start_order":
            for v in sides:
                if any(r.t-v[0].end <= Q(1, 1000) for r in v[1:]):
                    return "separation"
                if any(v[-1].t-r.end <= Q(1, 1000) for r in v[:-1]):
                    return "separation"
        if mode == "no_conflict" and any(all(v[j].bit for v in sides) for j in [0, -1]):
            return "conflict"
        if mode == "no_overlap":
            for side in sides:
                positive = [r for r in side if r.bit]
                if any(r.end >= s.t for r, s in pairwise(positive)):
                    return "overlap"
        return None

    def runs(self, mode):
        audit = Counter()
        out = {}
        for day, (key, good) in self.choose(mode, audit).items():
            links = self.by[key]
            audit["selected_links"] += len(links)
            audit["selected_usable"] += len(good)
            right = sorted(links, key=lambda x: self.pos[x.j])
            consecutive = set(pairwise(right))
            left = sorted(links, key=lambda x: self.pos[x.i])
            chains = []
            prior = None
            for x, y in pairwise(left):
                audit["candidate"] += 1
                if x not in good or y not in good:
                    audit["bad_anchor"] += 1
                    continue
                if (x, y) not in consecutive:
                    audit["not_neighbors"] += 1
                    continue
                sides = self.window(*key, x, y)
                reason = self.exclude(sides, mode)
                if reason:
                    audit[reason] += 1
                    continue
                if x != prior:
                    chains.append(([code(sides, 0)], []))
                claims, gaps = chains[-1]
                claims.append(code(sides, -1))
                gaps.append(tuple(tuple(int(r.bit)*z for r in v[1:-1])
                                  for v, z in zip(sides, (A, B))))
                audit["kept"] += 1
                prior = y
            out[day] = [Run(tuple(c), tuple(g)) for c, g in chains]
        return out, audit


def code(sides, i):
    return int(sides[0][i].bit)*A+int(sides[1][i].bit)*B


def summary(chains):
    curves = []
    loss = 0
    for run in chains:
        curve = frontier(run)
        e, h = min(curve.items())
        assert (e, h) == control(run, "free")[:2]
        curves.append(curve)
        for index in range(len(run.anchors)):
            keep = sum(control(part, "free")[1] for part in erase(run, index))
            loss = max(loss, h-keep)
    curve = total(curves)
    e, h = min(curve.items())
    later = min(v for k, v in curve.items() if k <= e+1)
    n = sum(len(c.gaps) for c in chains)
    marks = sum(sum(len(a)+len(b) for a, b in c.gaps) for c in chains)
    return (len(chains), n, n+len(chains), marks, e, h, later, max(curve)-e, loss), curve


def report(sample, mode):
    data, audit = sample.runs(mode)
    print("\n"+mode, *(f"{k}={v}" for k, v in sorted(audit.items())))
    all_runs = [run for d in data.values() for run in d]
    stats, curve = summary(all_runs)
    by_day = [summary(data.get(day, []))[0] for day in sample.days]
    print("rank chains intervals anchors interior_marks E0 H H_plus_one extra_errors erase_loss")
    if mode == "main":
        for i, row in enumerate(by_day, 1):
            print(i, *row)
    print("all", *stats)
    largest = max(range(len(by_day)), key=lambda i: by_day[i][1])
    strong = sum(v[1] >= 2 for v in by_day)
    positive = sum(v[5] > 0 for v in by_day)
    support = strong >= 3 and stats[1] >= 30
    print("dates any / two or more / H positive", sum(v[1] > 0 for v in by_day), strong, positive)
    print("largest rank and intervals, H without", largest+1, by_day[largest][1], stats[5]-by_day[largest][5])
    if support:
        print("decision", "yes" if positive >= 2 else "no")
    else:
        print("support insufficient")
    if mode == "main":
        print("pooled errors:H", *(f"{k}:{v}" for k, v in curve.items()))
        for name in ("free", "ordered", "two"):
            v = [control(run, name) for run in all_runs]
            print(name, "required edits / H / H if endpoints independent",
                  *map(sum, zip(*v)), "positive dates",
                  sum(any(control(r, name)[1] > 0 for r in runs) for runs in data.values()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser()
    parser.add_argument("s19a", type=Path)
    panel = Sample(parser.parse_args().s19a)
    for name in VARIANTS:
        report(panel, name)
