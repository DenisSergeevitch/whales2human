"""Immediate versus earlier repeats in S82R. See noise-repeats-plan.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

import openpyxl

SHA = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
TAGS = dict(zip("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
                "2015-03-31 2016-04-12".split(),
                "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw103a".split()))
EXTRA = "2016-04-12"
FLAGS = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
         "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}
SEC = 1_000_000


def us(x):
    return round(Decimal(str(x)) * SEC)


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    time: int
    focal: int
    noise: object
    gaps: tuple

    @property
    def end(self):
        return self.time + sum(self.gaps)


@dataclass(frozen=True)
class Trial:
    group: tuple
    time: int
    p: int
    a: int
    c: int
    urn: int
    near: int
    far: int
    other: int
    margin: int
    disjoint: int
    spacing: int
    previous: int

    @property
    def day(self):
        return self.group[0]

    @property
    def score(self):
        return self.near - self.far


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S82R Results.xlsx")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    groups, alternate = defaultdict(list), defaultdict(list)
    counts, dates = Counter(), Counter()
    rows = book["allcodas"].values
    header = next(rows)
    for i, row in enumerate(rows, 2):
        r = dict(zip(header, row))
        if r["Focal"] not in (0, 1):
            continue
        day = str(r["Date"])[:10]
        tag = r["Tag"]
        if day not in TAGS:
            counts["outside dates"] += 1
            continue
        # Row 5278 claims 54 clicks. Only 40 interval columns exist.
        # Keep its position but withhold the entire unusable gap vector.
        n = int(r["nClicks"])
        gaps = tuple(us(r[f"ICI{k}"]) for k in range(1, n)) if n <= 41 else ()
        x = Mark(i, tag, us(r["TsTo"]), r["Focal"], r["URN"], gaps)
        if tag != TAGS[day]:
            counts["other views"] += 1
            if x.focal:
                alternate[day, len(gaps)].append(gaps)
            continue
        counts["primary"] += 1
        dates[day, tag, x.focal] += 1
        groups[day, tag, r["REC"], r["Bout"]].append(x)
    book.close()
    print("All labelled roles", dict(counts))
    for day, tag in TAGS.items():
        print(day, tag, "focal/other", dates[day, tag, 1], dates[day, tag, 0])
    return groups, alternate


def matches(x, y):
    if len(x.gaps) != len(y.gaps):
        return 0
    dx, dy = sum(x.gaps), sum(y.gaps)
    for g, h in zip(x.gaps, y.gaps):
        u, v = g * dy, h * dx
        if 20 * max(u, v) > 23 * min(u, v):
            return 0
    return 1


def trials(groups, alternate):
    kept, flow = [], defaultdict(Counter)
    for group, marks in groups.items():
        day, tag, _, _ = group
        focal = sorted((x for x in marks if x.focal), key=lambda x: (x.time, x.line))
        starts = Counter(x.time for x in focal)
        other = [x.time for x in marks if not x.focal]

        def problem(x):
            if starts[x.time] > 1:
                return "tied"
            if len(x.gaps) < 2 or not all(15_000 <= g <= 600_000 for g in x.gaps):
                return "gaps"
            if any(all(abs(u-v) <= 2000 for u, v in zip(x.gaps, y))
                   for y in alternate[day, len(x.gaps)]):
                return "disputed"
            if tag in FLAGS and x.end >= SEC * (FLAGS[tag]-30):
                return "release"
            return None

        def between(left, right):
            return 100_000 <= right.time - left.end <= 10 * SEC

        used = set()
        for p, a, c in zip(focal, focal[1:], focal[2:]):
            track = flow["extra" if day == EXTRA else "dev", str(a.noise)]
            if a.noise not in (0, 1):
                track["unknown"] += 1
            elif reason := (problem(p) or problem(a)):
                track["prior_" + reason] += 1
            elif not (between(p, a) and between(a, c)):
                track["pause"] += 1
            elif reason := problem(c):
                track["target_" + reason] += 1
            else:
                track["kept"] += 1
                ids = {p.line, a.line, c.line}
                fresh = int(used.isdisjoint(ids))
                if fresh:
                    used.update(ids)
                pa, ac = a.time - p.time, c.time - a.time
                kept.append(Trial(
                    group, c.time, p.line, a.line, c.line, a.noise,
                    matches(a, c), matches(p, c),
                    int(any(a.end < t < c.time for t in other)),
                    int(any(a.end+100_000 < t < c.time-100_000 for t in other)),
                    fresh, int(2*max(pa, ac) <= 3*min(pa, ac)),
                    int(any(p.end < t < a.time for t in other))))
    for key, cnt in sorted(flow.items()):
        print("first exclusion or retained", key, sum(cnt.values()), dict(cnt))
    return sorted(kept, key=lambda x: (x.day, x.time, x.c))


def by(rows, key):
    groups = defaultdict(list)
    for t in rows:
        groups[key(t)].append(t)
    return groups


def summary(rows):
    return [(len(s), sum(t.near for t in s), sum(t.far for t in s),
             sum(t.score == 1 for t in s), sum(t.score == -1 for t in s))
            for s in ([t for t in rows if t.urn == u] for u in (1, 0))]


def gap(rows, field="score"):
    arms = by(rows, lambda t: t.urn)
    if len(arms) < 2:
        return None
    rates = [Fraction(sum(getattr(t, field) for t in arms[u]), len(arms[u]))
             for u in (1, 0)]
    return 100 * (rates[0]-rates[1])


def fmt(x):
    return "NA" if x is None else f"{float(x):+.3f}"


def avg(seq):
    return mean(seq) if seq else None


def report(label, rows, full=False):
    dates = by(rows, lambda t: t.day)
    diffs = {d: gap(v) for d, v in dates.items() if gap(v) is not None}
    mixed = [t for t in rows if t.day in diffs]
    print(label, summary(rows), "pooled", fmt(gap(rows)), "mixed days", len(diffs),
          "mixed cases", summary(mixed), "equal-date", fmt(avg(list(diffs.values()))))
    if diffs:
        print("  mixed date effects", {d: fmt(x) for d, x in diffs.items()})
    if full:
        print("unique focal rows", len({i for t in rows for i in (t.p, t.a, t.c)}),
              "groups", len(set(t.group for t in rows)))
        for d, v in dates.items():
            print(d, "groups", len(set(t.group for t in v)), summary(v), fmt(gap(v)))
        for key in ("near", "far"):
            print(key, "pooled", fmt(gap(rows, key)), "equal-date",
                  fmt(avg([gap(dates[d], key) for d in diffs])))
        values = list(diffs.values())
        if len(values) >= 2:
            tail = sum(sum(s*x for s, x in zip(signs, values)) >= sum(values)
                       for signs in product([-1, 1], repeat=len(values)))
            print("sign tail", f"{tail}/{2**len(values)}", "leave out",
                  {d: fmt((sum(values)-x)/(len(values)-1)) for d, x in diffs.items()})
    return diffs


def analyse(rows):
    print("Each arm: N, near matches, far matches, near only, far only. URN 1 then 0.")
    report("primary", rows, True)
    for name in ("disjoint", "spacing"):
        report(name, [t for t in rows if getattr(t, name)])
    report("with flags", [t for t in rows if t.group[1] in FLAGS])
    local = [v for v in by(rows, lambda t: t.group).values() if gap(v) is not None]
    per_day = defaultdict(list)
    for v in local:
        per_day[v[0].day].append(gap(v))
    print("within-group", len(local), "groups", len(per_day), "days",
          {d: fmt(mean(x)) for d, x in per_day.items()},
          "cases", summary([t for v in local for t in v]),
          "mean", fmt(avg([mean(x) for x in per_day.values()])))
    rotated = [replace(t, urn=v[i-1].urn) for v in by(rows, lambda t: t.day).values()
               for i, t in enumerate(v)]
    print("changed labels", sum(t.urn != r.urn for t, r in zip(rows, rotated)))
    report("rotated", rotated)
    for flag in ("other", "margin"):
        yes, no = [report(f"{flag}={b}", [t for t in rows if getattr(t, flag) == b])
                   for b in (1, 0)]
        changes = {d: yes[d]-no[d] for d in yes if d in no}
        print("interaction", flag, "days", len(changes),
              "mean", fmt(avg(list(changes.values()))), {d: fmt(x) for d, x in changes.items()})


def interaction(rows, key, field="score"):
    out = {}
    for d, group in by(rows, key).items():
        a, b = [gap([t for t in group if t.other == h], field) for h in (1, 0)]
        if a is not None and b is not None:
            out[d] = a - b
    return out


def challenge(rows):
    print("Post-score diagnostics")

    def day(t):
        return t.day

    def group(t):
        return t.group

    dates = interaction(rows, day)
    base = [t for t in rows if t.day in dates]
    for d, v in by(base, day).items():
        print(d, "with / without", [summary([t for t in v if t.other == h])
                                    for h in (1, 0)])
    for field in ("near", "far", "score"):
        values = interaction(base, day, field)
        pooled = interaction(base, lambda t: 0, field).get(0)
        print(field, "interaction", fmt(avg(list(values.values()))),
              "pooled on same days", fmt(pooled))
    local = interaction(rows, group)
    localdays = by(list(local), lambda g: g[0])
    print("four-cell groups", len(local), "days", len(localdays),
          fmt(avg([mean(local[g] for g in gs) for gs in localdays.values()])))
    for g, x in local.items():
        cell_counts = [sum(t.group == g and (t.urn, t.other) == pair for t in rows)
                       for pair in product((0, 1), repeat=2)]
        print("  group", g, "00/01/10/11", cell_counts, fmt(x))

    def test(name, data, changes=None):
        values = interaction(data, day)
        common = dates.keys() & values.keys()
        print(name, "N", len(data), "changed", changes, "interaction",
              fmt(avg(list(values.values()))), {d: fmt(x) for d, x in values.items()},
              "common dates original / check", len(common),
              fmt(avg([dates[d] for d in common])), fmt(avg([values[d] for d in common])))

    test("disjoint", [t for t in rows if t.disjoint])
    test("previous pause", [replace(t, other=t.previous) for t in rows],
         sum(t.previous != t.other for t in rows))
    for field, key, step in (("other", group, 1), ("other", group, -1), ("urn", day, 1)):
        shifted, changes = [], 0
        for v in by(rows, key).values():
            for i, t in enumerate(v):
                flag = getattr(v[(i-step) % len(v)], field)
                shifted.append(replace(t, **{field: flag}))
                changes += flag != getattr(t, field)
        test(f"{field} shift {step}", shifted, changes)
        if field == "other" and step == 1:
            print("  disagreements with previous pause", sum(t.other != t.previous for t in shifted))

    # Delete whole clusters without reconnecting adjacent trials.
    # Restrict to original four-cell dates, including in the denominator.
    for name, keys in [("focal row", lambda t: (t.p, t.a, t.c)),
                       ("group", lambda t: (t.group,))]:
        dropped = defaultdict(set)
        for t in base:
            for k in keys(t):
                dropped[k].add(t.c)
        effects = []
        for k, omit in dropped.items():
            kept = [t for t in base if t.c not in omit]
            values = interaction(kept, day)
            if set(values) == set(dates):
                effects.append((mean(values.values()), k))
            else:
                print("  lost support", name, k, sorted(set(dates) - set(values)))
        print("drop", name, "tried", len(dropped), "lost support", len(dropped)-len(effects))
        if effects:
            print("range and IDs", [(fmt(x), k) for x, k in (min(effects), max(effects))])


@dataclass(frozen=True)
class Choice:
    trial: Trial
    b: Mark
    c: Mark
    clearance: int

    @property
    def own(self):
        return self.trial.near

    @property
    def copy(self):
        return matches(self.b, self.c)

    @property
    def day(self):
        return self.trial.day


def shape_report(label, choices, full=False):
    dates = by(choices, lambda x: x.day)
    effects = {}
    for d, v in dates.items():
        effects[d] = 100 * Fraction(sum(x.copy-x.own for x in v), len(v))
    cells = Counter((x.copy, x.own) for x in choices)
    print(label, "N", len(choices), "B only / A only / both / neither",
          [cells[k] for k in ((1, 0), (0, 1), (1, 1), (0, 0))],
          "mean", fmt(avg(list(effects.values()))), {d: fmt(x) for d, x in effects.items()})
    if full and len(dates) > 1:
        print("  omit", {d: fmt((sum(effects.values())-x)/(len(dates)-1))
                         for d, x in effects.items()})


def shape_test(rows, groups, cases):
    print("Equal counts, different shapes")
    index = {x.line: x for v in groups.values() for x in v}
    flow, choices = Counter(), []
    for t in rows:
        a, c = index[t.a], index[t.c]
        between = [b for b in groups[t.group] if not b.focal and a.end < b.time < c.time]
        if len(between) != 1:
            flow["multiple" if between else "absent"] += 1
            continue
        b = between[0]
        clearance = min(b.time-a.end, c.time-b.end)
        if b.time-a.end < 100_000:
            flow["left"] += 1
        elif c.time-b.end < 100_000:
            flow["right"] += 1
        elif len(b.gaps) < 2 or not all(15_000 <= g <= 600_000 for g in b.gaps):
            flow["invalid"] += 1
        elif len(b.gaps) != len(a.gaps):
            flow["different count"] += 1
        elif matches(a, b):
            flow["similar shape"] += 1
        else:
            flow["kept"] += 1
            choices.append(Choice(t, b, c, clearance))
    print("  flow", dict(flow), "A and B counts", dict(Counter(len(x.b.gaps)+1 for x in choices)))
    shape_report("all", choices, True)
    shape_report("200 ms", [x for x in choices if x.clearance >= 200_000])
    shape_report("disjoint", [x for x in choices if x.trial.disjoint])
    for u in (1, 0):
        shape_report(f"URN={u}", [x for x in choices if x.trial.urn == u])
    gain = defaultdict(list)
    for v in by(choices, lambda x: (x.day, len(x.b.gaps))).values():
        if len(v) < 2:
            continue
        for i, x in enumerate(v):
            gain[x.day].append((x.copy, matches(v[i-1].b, x.c)))
    contrasts = {d: 100*Fraction(sum(a-b for a, b in v), len(v)) for d, v in gain.items()}
    paired = [pair for v in gain.values() for pair in v]
    print("  rotation N", len(paired), "actual / shifted",
          [sum(pair[k] for pair in paired) for k in (0, 1)],
          "mean", fmt(avg(list(contrasts.values()))), {d: fmt(x) for d, x in contrasts.items()})
    # Post-score direction check. The same B can also resemble the earlier P.
    print("  B matches C and/or P (C,P)",
          dict(Counter((x.copy, matches(x.b, index[x.trial.p])) for x in choices)))
    # Post-score check. Each target gets equal weight inside each date.
    # Require each decoy to disagree with the real A, as the real B did.
    for scope in ("date", "group"):
        pairs = defaultdict(list)
        coverage = Counter()
        for x in choices:
            alternatives = [y.b for y in choices if y.day == x.day and y.b.line != x.b.line
                            and (scope == "date" or y.trial.group == x.trial.group)
                            and len(y.b.gaps) == len(x.b.gaps)
                            and not matches(index[x.trial.a], y.b)]
            coverage[len(alternatives), x.copy] += 1
            if cases:
                print("  audit", scope, x.day, "C", x.c.line, "B matches C / P",
                      x.copy, matches(x.b, index[x.trial.p]), "other Bs", [b.line for b in alternatives])
            if alternatives:
                for name, target in (("C", x.c), ("P", index[x.trial.p])):
                    hits = sum(matches(b, target) for b in alternatives)
                    pairs[x.day, name].append((matches(x.b, target), Fraction(hits, len(alternatives))))
        print("  coverage by (donors, actual hit)", scope, dict(coverage))
        print("  post-score decoys", scope, "day and target N, observed, expected",
              {d: (len(v), sum(o for o, _ in v), round(float(sum(e for _, e in v)), 3))
               for d, v in pairs.items()})
    if cases:
        print("  day P A B C noise B-match A-match clearance-us disjoint")
        for x in choices:
            t = x.trial
            print("  case", x.day, t.p, t.a, x.b.line, t.c, t.urn,
                  x.copy, x.own, x.clearance, t.disjoint)

    return choices


def check_rows(rows, expected):
    """Match the independent XML/SQLite recount. Header-free sorted integer CSV."""
    payload = "".join(",".join(map(str, r)) + "\n" for r in sorted(rows))
    if sha256(payload.encode("ascii")).hexdigest() != expected:
        raise ValueError("Decisions differ from the independent recount")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", action="store_true", help="print worksheet line IDs and flags")
    parser.add_argument("--challenge", action="store_true", help="run extra interaction diagnostics")
    args = parser.parse_args()
    groups, alternate = read(args.workbook)
    all_rows = trials(groups, alternate)
    decisions = []
    for extra in (False, True):
        print("Separate replay" if extra else "Development")
        part = [t for t in all_rows if (t.day == EXTRA) == extra]
        analyse(part)
        if args.challenge:
            challenge(part)
        decisions.extend(shape_test(part, groups, args.cases))
    keys = "p a c urn near far other margin disjoint spacing".split()
    check_rows([tuple(getattr(t, k) for k in keys) for t in all_rows],
               "a3a70c28c3dfd207294de58c8bb9061bc45d679a4405bb3b989ba3b2a429d610")
    check_rows([(x.trial.p, x.trial.a, x.b.line, x.trial.c, x.trial.urn,
                 x.own, x.copy, x.trial.disjoint) for x in decisions],
               "8f773f134c54ffe3567f4f4afb655186f8df65c2dc6017911273785ccdf7693f")
    print("Recount agrees for", len(all_rows), "triples and", len(decisions), "shape choices")
    if args.cases:
        writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        writer.writerow(keys)
        for t in all_rows:
            writer.writerow([getattr(t, k) for k in keys])
