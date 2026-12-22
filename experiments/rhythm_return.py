"""Conditional three-click forecast. See rhythm-return-plan.md before scoring."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import continuation as cal
import pair_range as clock

SECOND = 10**9
LEAD = SECOND // 10
HORIZON = 8 * SECOND


def ns(s):
    # Preserve fractional nanoseconds for the exact cross-table check.
    return Decimal(s) * SECOND


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: str
    t: Decimal
    gaps: tuple
    duration: Decimal
    truncated: bool

    @property
    def end(self):
        return self.t + (self.duration if self.truncated else sum(self.gaps))

    @property
    def span(self):
        return sum(self.gaps[:2])

    def value(self, shape):
        return self.gaps[1]/self.gaps[0] if shape else self.span


def load(root, alternate=False, details=False):
    if alternate:
        path = root / "S19A/roles.csv"
        expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Wrong S19A release")
    else:
        path = cal.check(root, "S01/sperm-whale-dialogues.csv")
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            short = alternate and n > 41
            gaps = () if short else tuple(ns(r[f"ICI{j}"]) for j in range(1, n))
            if details and i == (883 if alternate else 893):
                print("sum minus duration in us", i, (sum(gaps)-ns(r["Duration"]))/1000)
            yield Call(i, r["REC"], r["Whale"], ns(r["TsTo"]), gaps, ns(r["Duration"]), short)


@dataclass(frozen=True)
class Run:
    day: str
    rows: tuple   # includes initial B and all observed calls, even planted omissions
    a: tuple
    b: bool       # whether the final interval has the role B marked

    @property
    def k(self):
        return len(self.a)-2

    @property
    def target(self):
        return self.a[-1].row

    @property
    def wait(self):
        return self.a[-1].t - self.a[-2].t

    def d(self, j, shape=False):
        return abs(log(self.a[j].value(shape)/self.a[0].value(shape)))

    def error(self):
        """Persistence error, halfway error and gain, in natural log units."""
        origin, prev, nxt = (self.a[i].span for i in (0, -2, -1))
        a = abs(log(nxt/prev))
        b = abs(log(nxt/prev)-0.5*log(origin/prev))
        return a, b, a-b


def select(calls, dates, mode="strict"):
    groups = defaultdict(list)
    for c in calls:
        if c.rec[2:6] in dates:
            groups[c.rec].append(c)
    runs, losses = [], Counter()
    for rec, group in sorted(groups.items()):
        seq = sorted(group, key=lambda c: (c.t, c.row))
        counts = Counter(c.t for c in seq)
        last_end = -1
        for i, first in enumerate(seq[:-1]):
            older = last_end > first.t
            last_end = max(last_end, first.end)
            anchor = seq[i+1]
            if first.role == anchor.role:
                continue
            # Each immediate role change is an opportunity to start a history.
            # In hide mode keep the intervening B for eligibility, but
            # score as though it were absent in the first A-to-A gap.
            for k in ([1] if mode == "hide" else range(3)):
                def add(reason):
                    losses[k, reason] += 1

                if older:
                    add("older active")
                    continue
                j = i+2+k+(mode == "hide")
                if j >= len(seq):
                    add("end before test")
                    continue
                previous = seq[i+2:j]
                expected = [first.role, anchor.role] if mode == "hide" else [anchor.role]*k
                if [c.role for c in previous] != expected:
                    add("not this run")
                    continue
                back = seq[j].role == first.role
                j += back
                if j >= len(seq):
                    add("no next row")
                    continue
                if seq[j].role != anchor.role or (mode == "hide" and not back):
                    add("wrong next role")
                    continue
                rows = tuple(seq[i:j+1])
                aa = tuple(c for c in rows if c.role == anchor.role)
                if any(counts[c.t] > 1 or len(c.gaps) < 2 or min(c.gaps) <= 0 for c in rows):
                    add("ties or bad clicks")
                elif anchor.t-first.t > HORIZON or any(y.t-x.t > HORIZON for x, y in pairwise(aa)):
                    add("horizon")
                elif mode == "overlap":
                    # Initial B may overlap A0. Any returning B still ends
                    # at least 100 ms before target. No A-A overlap.
                    if (first.end >= rows[2].t or any(x.end > y.t for x, y in pairwise(aa))
                            or (back and rows[-2].end+LEAD > rows[-1].t)):
                        add("overlap or lead")
                    else:
                        runs.append(Run(dates[rec[2:6]], rows, aa, back))
                elif any(x.end+LEAD > y.t for x, y in pairwise(rows)):
                    add("overlap or lead")
                else:
                    runs.append(Run(dates[rec[2:6]], rows, aa, back))
    if mode == "strict":
        for k in range(3):
            print("loss", k, {s: v for (n, s), v in losses.items() if n == k})
    return runs


def match(runs, details):
    options = []
    for b in runs:
        if not b.b or not b.k:
            continue
        for n in runs:
            if n.b or (b.day, b.k) != (n.day, n.k):
                continue
            if any(b.rows[i].role != n.rows[i].role for i in (0, 1)):
                continue
            if n.a[-1].t-n.a[-2].end < sum(n.rows[0].gaps)+2*LEAD:
                continue
            delta = abs(b.d(-2)-n.d(-2))
            if max(b.wait, n.wait)*2 > 3*min(b.wait, n.wait) or delta > 0.15:
                continue
            options.append((abs(log(b.wait/n.wait))+delta, b.target, n.target, b, n))
    if details:
        for b in runs:
            if b.b and b.k:
                print("options", b.target, [(j, n.a[-1].rec == b.a[-1].rec)
                                            for _, i, j, _, n in options if i == b.target])
    used = set()
    for _, i, j, b, n in sorted(options, key=lambda p: p[:3]):
        if i not in used and j not in used:
            used.update((i, j))
            yield b, n


def disjoint(runs):
    used = set()
    for r in sorted(runs, key=lambda x: (x.day, x.a[-1].t, x.target)):
        if used.isdisjoint(r.rows):
            used.update(r.rows)
            yield r


def fmt(x):
    return f"{x:.6f}"


def signs(xs):
    return (sum(x > 0 for x in xs), sum(x < 0 for x in xs), sum(x == 0 for x in xs))


def by_day(label, rows, details=False):
    if not rows:
        print(label, "none")
        return
    groups = defaultdict(list)
    for day, gain in rows:
        groups[day].append(gain)
    stats = [mean(gs) for _, gs in sorted(groups.items())]
    omit = [mean(stats[:i]+stats[i+1:]) for i in range(len(stats)) if len(stats) > 1]
    print(label, "n", len(rows), "dates", len(stats), "equal", fmt(mean(stats)),
          "omit", (fmt(min(omit)), fmt(max(omit))) if omit else "NA")
    if details:
        for d, gs in sorted(groups.items()):
            print("day", d, len(gs), fmt(mean(gs)), signs(gs))


def forecast(label, runs, details=False):
    if runs:
        last, half, gain = zip(*(r.error() for r in runs))
        calls = {c for r in runs for c in r.rows}
        print(label, "pooled last half gain", *map(fmt, map(mean, (last, half, gain))),
              "wins losses ties", signs(gain), "REC", len({r.rows[0].rec for r in runs}),
              "codas", len(calls), "clicks", sum(1+len(c.gaps) for c in calls))
    by_day(label, [(r.day, r.error()[2]) for r in runs], details)


def movement(label, runs):
    for shape in (False, True):
        if not runs:
            continue
        delta = [r.d(-2, shape)-r.d(-1, shape) for r in runs]
        print(label, "shape" if shape else "pace", len(runs), "closer farther equal",
              signs(delta), "mean d before after", fmt(mean(r.d(-2, shape) for r in runs)),
              fmt(mean(r.d(-1, shape) for r in runs)))
    if runs:
        change = [r.a[-1].span-r.a[-2].span for r in runs]
        print(label, "slower faster equal", signs(change), "median ms", fmt(median(change)/1000000))


def second_tag(root, gaps, raw, details):
    pairs, _, marks = clock.link(clock.read(root))
    pool = [(a, b) for _, group, _ in pairs.values() for a, b in group]
    times = Counter(x["row"] for pair in pool for x in pair)
    other = {}
    for pair in pool:
        if any(times[x["row"]] != 1 or clock.competing(x, marks) for x in pair):
            continue
        a, b = (x["row"] for x in pair)
        other[a], other[b] = raw[b], raw[a]
    assessed = Counter()
    for x, y in gaps:
        if x not in other or y not in other:
            continue
        a, b = other[x], other[y]
        if a.rec != b.rec or a.t >= b.t:
            continue
        extra = [c.row for c in raw.values() if c.rec == a.rec and
                 a.end+LEAD < c.t < b.t-LEAD]
        assessed["checked"] += 1
        assessed["extra"] += bool(extra)
        if details:
            print("alternate", x, y, a.row, b.row, "extra",
                      [(z, 1+len(raw[z].gaps), float((raw[z].t-a.end)/1000000)) for z in extra])
    print("N intervals", len(gaps), "other view", dict(assessed))


def line(r):
    # Absolute spans tell a contraction from an overshoot in the right direction.
    ids = [c.row for c in r.rows]
    spans = [float(c.span/1000000) for c in r.a]
    print("path", r.day, r.k, ids, "A ms", spans, "step", fmt(log(spans[-1]/spans[-2])),
          "recovery", fmt(r.d(-2)-r.d(-1)), "gain", fmt(r.error()[2]))


def alignment(original, ret, alt, details):
    # A post hoc sensitivity analysis. Never change the rows used for scoring.
    index = defaultdict(list)
    for c in alt:
        index[c.rec[:6], c.t].append(c)
    eligible = {tuple(c.row for c in r.rows): r for r in ret}
    common, other, substitute = [], [], []
    for old in original:
        links = [index[c.rec[:6], c.t] for c in old.rows]
        if any(len(xs) != 1 for xs in links):
            print("no unique onset", [c.row for c, xs in zip(old.rows, links) if len(xs) != 1])
            continue
        rows = tuple(xs[0].row for xs in links)
        if details:
            for x, (y,) in zip(old.rows, links):
                if x.rec != y.rec or x.gaps != y.gaps or x.role != y.role:
                    print("alignment", x.row, y.row, "same REC, role", x.rec == y.rec,
                          x.role == y.role, "counts", len(x.gaps)+1, len(y.gaps)+1,
                          "same gaps", x.gaps == y.gaps, "nonpositive fields",
                          [j for j, g in enumerate(y.gaps, 1) if g <= 0])
        if rows not in eligible:
            print("outside S19A run set", old.target, rows)
            continue
        new = eligible[rows]
        common.append(old)
        other.append(new)
        if new.a[0].row == 883:
            assert old.a[0].row == 893
            print("second gap us", new.a[0].gaps[1]/1000, "equal remaining gaps",
                  old.a[0].gaps == new.a[0].gaps[:1]+new.a[0].gaps[2:])
            # Only the reference span is used in error(), never its role or REC.
            new = Run(new.day, new.rows, (old.a[0],)+new.a[1:], True)
        substitute.append(new)
    for label, cases in (("shared S01", common), ("shared S19A", other),
                         ("sensitivity only", substitute)):
        by_day(label, [(r.day, r.error()[2]) for r in cases])


def retag(alt, dates, original, details):
    print("S19A")
    candidates = select(alt, dates)
    ret = [r for r in candidates if r.b and r.k]
    forecast("alternate annotation", ret, True)
    if details:
        for r in ret:
            line(r)
    if original is None:
        print("extra day", dict(Counter((r.k, r.b) for r in candidates)))
        return

    def signature(r):
        return tuple((c.rec, c.t, c.gaps) for c in r.rows)

    # Strict B histories have exactly two roles in the same order for fixed k.
    # An exact signature plus that pattern permits a local renumbering.
    old = {signature(r): r.target for r in original}
    new = {signature(r): r.target for r in ret}
    print("unchanged histories", len(old.keys() & new.keys()),
          "unmatched S01", sorted(old[x] for x in old.keys()-new.keys()),
          "unmatched S19A", sorted(new[x] for x in new.keys()-old.keys()))
    alignment(original, ret, alt, details)


def catalogue(s01, s19, details):
    """One-to-one tag/onset joins, ignoring section names for diagnosis only."""
    def group(calls):
        index = defaultdict(list)
        for c in calls:
            index[c.rec[:6], c.t].append(c)
        return index

    a, b = group(s01), group(s19)
    counts = Counter()
    for key, rows in a.items():
        matches = b.get(key, [])
        if len(rows) != 1 or len(matches) != 1:
            counts["no unique join"] += len(rows)
            continue
        x, y = rows[0], matches[0]
        if any(len(c.gaps) < 2 or min(c.gaps) <= 0 for c in (x, y)):
            counts["invalid"] += 1
            continue
        counts["eligible"] += 1
        counts["span differs"] += x.span != y.span
        if len(y.gaps) != len(x.gaps)+1:
            continue
        where = [i for i in range(len(y.gaps)) if y.gaps[:i]+y.gaps[i+1:] == x.gaps]
        if len(where) == 1:
            j = where[0]
            counts["one extra"] += 1
            residual = x.duration-sum(x.gaps)
            agrees = abs(y.gaps[j]-residual) <= 100  # 0.1 microsecond
            counts["residual"] += agrees
            counts["early"] += j < 2
            counts["early residual"] += j < 2 and agrees
            if details:
                print("extra gap", x.row, y.row, "position", j+1, "us",
                      y.gaps[j]/1000, "residual us", residual/1000)
    print("catalogue", dict(counts))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    raw = {c.row: c for c in load(args.root, details=args.details)}
    alt = list(load(args.root, True, args.details))
    for name, dates in (("development", cal.DEV), ("spent", cal.LATER)):
        print(name)
        catalogue([c for c in raw.values() if c.rec[2:6] in dates], alt, args.details)
        runs = select(raw.values(), dates)
        for k in range(3):
            for back in (False, True):
                group = [r for r in runs if r.k == k and r.b == back]
                movement(("B" if back else "N")+str(k), group)
                if args.details:
                    for r in group:
                        print("target", r.day, k, "B" if r.b else "N", *[c.row for c in r.rows],
                              "gain", fmt(r.error()[2]), "recovery", fmt(r.d(-2)-r.d(-1)))
        back = [r for r in runs if r.b and r.k]
        print("B reentries by k", dict(Counter(r.k for r in back)))
        forecast("reentry", back, True)
        movement("reentry", back)
        forecast("N", [r for r in runs if not r.b and r.k], True)
        forecast("same count", [r for r in back if len({len(c.gaps) for c in r.a}) == 1])
        forecast("disjoint", list(disjoint(back)))
        relaxed = [r for r in select(raw.values(), dates, "overlap") if r.b and r.k]
        forecast("overlap", relaxed)
        parts = defaultdict(list)
        for r in relaxed:
            parts[r.rows[0].end > r.a[0].t, r.a[-2].end > r.rows[-2].t].append(r)
        for key, subset in sorted(parts.items()):
            forecast("overlap initial/return "+str(key), subset)
        forecast("hidden", select(raw.values(), dates, "hide"))
        matched = list(match(runs, args.details))
        if len(back) < 10 or len({r.day for r in back}) < 3:
            print("forecast support below plan minimum")
        if len(matched) < 10 or len({b.day for b, n in matched}) < 3:
            print("matched support below plan minimum")
        by_day("matched gain", [(b.day, b.error()[2]-n.error()[2]) for b, n in matched], True)
        by_day("prior recovery", [(b.day, b.d(-3)-b.d(-2)-n.d(-3)+n.d(-2))
                                  for b, n in matched])
        by_day("actual recovery", [(b.day, b.d(-2)-b.d(-1)-n.d(-2)+n.d(-1))
                                   for b, n in matched])
        if args.details:
            for r in back:
                line(r)
            for b, n in matched:
                print("match", b.day, b.k, b.target, n.target)
        gaps = sorted({(r.a[-2].row, r.target) for r in runs if not r.b})
        second_tag(args.root, gaps, raw, args.details)
        retag(alt, dates, back, args.details)
    retag(alt, {"103a": "20160412"}, None, args.details)


if __name__ == "__main__":
    main()
