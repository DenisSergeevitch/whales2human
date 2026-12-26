"""Reconstruct T-896 disagreements and rotate the two roles within fixed choices."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path

HASHES = {
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "pairs.csv": "35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128",
}
DATES = {
    "2014-04-16": ("sw106a sw106b", "sw106a", 30655),
    "2014-04-24": ("sw114a sw114b", "sw114b", 23390),
    "2014-04-29": ("sw119a sw119b", "sw119a", 33470),
    "2015-03-02": ("sw061b", "sw061b", 26830),
    "2015-03-19": ("sw078a sw078b sw078c", "sw078a", 35600),
    "2015-03-26": ("sw085a", "sw085a", 34260),
    "2015-03-31": ("sw090a sw090b", "sw090b", 32485),
}
DAY = {tag: day for day, (tags, _, _) in DATES.items() for tag in tags.split()}


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    rec: str
    section: str
    focal: bool
    start: float
    end: float
    n: int
    gaps: tuple
    complete: bool

    @property
    def label(self):
        return min(8, max(3, self.n))


@dataclass(frozen=True)
class Trial:
    p: Call
    a: Call
    q: Call

    @property
    def day(self):
        return DAY[self.q.tag]

    @property
    def margin(self):
        return (self.q.label == self.p.label) - (self.q.label == self.a.label)


def read(root):
    files = {}
    for name, digest in HASHES.items():
        raw = (root / name).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Wrong SHA-256 for {name}")
        files[name] = csv.DictReader(raw.decode("utf-8-sig").splitlines())

    names = defaultdict(set)
    for r in files["dialogues.csv"]:
        if r["REC"].startswith("sw061b"):
            names[Decimal(r["TsTo"])].add(r["REC"])
    linked = {int(r[k]) for r in files["pairs.csv"] if r["table"] == "S19A"
              for k in ("line", "other_line")}
    calls = []
    for line, r in enumerate(files["retag.csv"], 2):
        if r["Tag"] not in DAY or r["Focal"] not in {"1.0", "0.0"}:
            continue
        rec = section = r["REC"]
        if rec == "sw061b00":
            section, = names[Decimal(r["TsTo"])]
        n = int(float(r["nClicks"]))
        gaps = tuple(float(r[f"ICI{k}"] or "0") for k in range(1, min(n, 41)))
        ok = len(gaps) == n - 1 and all(g > 0 for g in gaps)
        start = float(r["TsTo"])
        end = start + (sum(gaps) if ok else float(r["Duration"]))
        calls.append(Call(line, r["Tag"], rec, section, r["Focal"] == "1.0",
                          start, end, n, gaps, ok))
    return calls, linked


def disputes(calls):
    groups = defaultdict(list)
    for c in calls:
        if c.focal:
            groups[DAY[c.tag], c.n, len(c.gaps)].append(c)
    bad = set()
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs(x - y) < .002 for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.row, b.row))
    return bad


def reconstruct(calls, literal):
    recordings = defaultdict(list)
    for c in calls:
        recordings[c.tag, c.rec if literal else c.section].append(c)
    stats = Counter()
    trials = []
    for group in recordings.values():
        own = sorted((c for c in group if c.focal), key=lambda c: (c.start, c.row))
        others = [c for c in group if not c.focal]
        stats["no_previous"] += int(bool(own))
        for p, q in pairwise(own):
            gap = q.start - p.end
            if not 0 < gap <= 30:
                stats["too_long" if gap > 30 else "overlap"] += 1
                continue
            stats["gaps"] += 1
            a = max((c for c in others if p.end < c.end < q.start),
                    key=lambda c: (c.end, c.row), default=None)
            if a is None:
                stats["no_cue"] += 1
                continue
            stats["cues"] += 1
            if p.label == a.label:
                stats["agree"] += 1
            else:
                trials.append(Trial(p, a, q))
    print(len(recordings), "recordings", dict(sorted(stats.items())))
    return trials, stats


def exclusion(t, linked, disputed):
    _, tag, flag = DATES[t.day]
    calls = (t.p, t.a, t.q)
    if t.q.tag != tag:
        return "other_view"
    if any(c.end >= flag - 30 for c in calls):
        return "release"
    if not all(c.complete for c in calls):
        return "incomplete"
    if any(c.row in linked for c in calls):
        return "linked"
    if t.p.row in disputed or t.q.row in disputed:
        return "disputed"
    if t.a.start <= t.p.end:
        return "overlap"
    return "keep"


def groups(trials, level):
    cells = defaultdict(list)
    for t in sorted(trials, key=lambda t: (t.q.start, t.q.row)):
        choices = tuple(sorted((t.p.label, t.a.label)))
        section = getattr(t.q, level)
        cells[t.q.tag, section, choices].append(t)
    return cells


def rotations(cell):
    # +1 for the smaller offered class, -1 for the larger, 0 for neither.
    small = min(cell[0].p.label, cell[0].a.label)
    roles = [1 if t.p.label == small else -1 for t in cell]
    answers = [r * t.margin for r, t in zip(roles, cell)]
    return [sum(r * y for r, y in zip(roles[k:] + roles[:k], answers))
            for k in range(len(cell))]


def order_check(trials, level):
    """Post hoc. Extreme margins if even cyclic order can change."""
    low = high = movable = 0
    for (_, _, (small, large)), cell in groups(trials, level).items():
        m = sum(t.p.label == small for t in cell)
        values = sorted((t.q.label == small) - (t.q.label == large) for t in cell)
        # Rows assigned small have positive sign, the remaining rows negative.
        worst = 2 * sum(values[:m]) - sum(values)
        best = 2 * sum(values[len(values) - m:]) - sum(values)
        low += worst
        high += best
        if worst < best:
            movable += len(cell)
    print("  any permutation: range", low, high, "variable rows", movable)
    for role in ("P", "A", "neither"):
        subset = [t for t in trials if role == (
            "P" if t.p.label == 5 else "A" if t.a.label == 5 else "neither")]
        hits = Counter(t.margin for t in subset)
        print("  five from", role, "n/P/A/neither/five", len(subset),
              hits[1], hits[-1], hits[0], sum(t.q.label == 5 for t in subset))


def summary(name, trials, level="section", detail=False):
    wins = Counter(t.margin for t in trials)
    n = len(trials)
    d = wins[1] - wins[-1]
    five = sum(t.q.label == 5 for t in trials)
    cells = groups(trials, level)
    lo = hi = both = variable = weight = 0
    expected = repeat = copy = Fraction()
    for key, cell in cells.items():
        scores = rotations(cell)
        lo += min(scores)
        hi += max(scores)
        expected += Fraction(sum(scores), len(scores))
        sides = defaultdict(Counter)
        for t in cell:
            sides[t.p.label][t.margin] += 1
        if len(sides) == 2:
            both += len(cell)
            variable += len(cell) if min(scores) < max(scores) else 0
            m = min(c.total() for c in sides.values())
            for c in sides.values():
                repeat += Fraction(m * c[1], c.total())
                copy += Fraction(m * c[-1], c.total())
            weight += 2 * m
            if detail:
                print("  both", key, "n", len(cell), "D", scores[0],
                      "mean", Fraction(sum(scores), len(scores)), "range", min(scores), max(scores))
    extra = d - expected
    test = "clears" if d > 0 and 2 * extra >= d else "fails"
    if not variable:
        test = "fixed" if n else "no rows"
    rate = f"{float(extra/n):+.4f}" if n else "NA"
    balanced = f"{float(repeat/weight):.4f}/{float(copy/weight):.4f}" if weight else "NA"
    print(f"{name:15} {n:3} {wins[1]:3} {wins[-1]:2} {wins[0]:2} {five:3} {d:3}"
          f" {float(expected):7.3f} {float(extra):+7.3f} {rate:>7} {lo:3} {hi:3}"
          f" {len(cells):3} {both:3} {variable:3} {weight:3} {balanced:>13} {test}")
    if detail:
        print("  exact E", expected, "extra", extra, "max extra", hi - expected)
        order_check(trials, level)


def inventory(calls):
    print("date tag sections calls focal first_mark_s last_mark_s fallback strict_view")
    for tag, day in DAY.items():
        view = [c for c in calls if c.tag == tag]
        print(day, tag, len({c.section for c in view}), len(view),
              sum(c.focal for c in view), min(c.start for c in view),
              max(c.end for c in view), sum(not c.complete for c in view),
              tag == DATES[day][1])


def main(root, cases):
    calls, linked = read(root)
    if cases:
        inventory(calls)
    disputed = disputes(calls)
    repairs = [c for c in calls if c.rec != c.section]
    print(len(calls), "calls including", sum(c.focal for c in calls), "focal,",
          len(repairs), "restored in", len({c.section for c in repairs}), "sections")
    raw, counts = reconstruct(calls, True)
    if (counts["gaps"], counts["cues"], Counter(t.margin for t in raw)) != (
            991, 406, {1: 101, -1: 21, 0: 34}):
        raise ValueError("Resolve T-896 discrepancy before comparing roles")
    restored, _ = reconstruct(calls, False)
    print("Lost/gained triplets", len(set(raw) - set(restored)), len(set(restored) - set(raw)))
    flags = {t: exclusion(t, linked, disputed) for t in restored}
    strict = [t for t in restored if flags[t] == "keep"]
    print("Strict filter", dict(Counter(flags.values())))
    print("sample            n   P  A  -   5   D       E   extra extra/n min max"
          " grp two var 2*m balanced(P/A) half")
    for name, sample, level in (("literal", raw, "rec"), ("restored", restored, "section"),
                                ("strict", strict, "section")):
        summary(name, sample, level, True)
        summary(name + "_by_tag", sample, "tag")
        for day in DATES:
            summary(day, [t for t in sample if t.day == day], level)
        for day in DATES:
            summary("omit " + day, [t for t in sample if t.day != day], level)
        if cases:
            print("sample day tag section P_line A_line Q_line P_hit A_hit screen")
            for t in sample:
                print(name, t.day, t.q.tag, getattr(t.q, level), t.p.row, t.a.row, t.q.row,
                      int(t.margin == 1), int(t.margin == -1), flags.get(t, "literal_only"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true", help="show tag inventory and trial locators")
    args = parser.parse_args()
    main(args.root, args.cases)
