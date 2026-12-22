"""Flag a recent-list outsider in a recording without names or speaker counts."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, islice, product
from datetime import date, datetime
from math import comb, inf, log, sqrt
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import openpyxl

SHA = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
LIMIT = .10
MODES = ("absent", "spacing", "duration", "both")


class Call(NamedTuple):
    key: int
    day: date
    unit: str
    rec: str
    name: str
    kind: tuple
    gaps: tuple


def groups(rows, key):
    data = defaultdict(list)
    for row in rows:
        data[key(row)].append(row)
    return data


def catalog(path):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected edition of Results.xlsx")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    table = book["allcodas"].values
    fields = next(table)
    entries = []
    unnamed = 0
    units = defaultdict(set)
    for k, cells in enumerate(islice(table, 4930), 1):
        row = dict(zip(fields, cells))
        assert row["codaNUM2018"] == k
        name = str(row["IDN"])
        if not (name.isdigit() and len(name) == 4):
            unnamed += 1
            continue
        units[name].add(row["Unit"])
        n = row["nClicks"]
        gaps = tuple(round(1e9*(row[f"ICI{i}"] or 0)) for i in range(1, n))
        if gaps and min(gaps) > 0:
            assert abs(sum(gaps)-row["Duration"]*1e9) < 1
        kind = row["ELKI2name"].split()[-1], n
        entries.append(Call(k, row["Date"].date(), row["Unit"], row["REC"], name, kind, gaps))
    book.close()
    assert k == 4930 and all(len(v) == 1 for v in units.values())
    print("all", k, "no ID", unnamed, "named", len(entries), "IDs", len(units))
    return entries


def screen(entries):
    counts = Counter()
    keep = [c for c in entries if len(c.gaps) >= 3 and min(c.gaps) > 0]
    counts["short or invalid"] = len(entries)-len(keep)
    disputed = set()
    for g in groups(keep, lambda c: (c.day, len(c.gaps))).values():
        for a, b in combinations(g, 2):
            if a.name != b.name and max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) <= 2_000_000:
                disputed.update((a.key, b.key))
    clean, seen = [], set()
    for c in keep:
        dup = c.day, c.name, c.gaps
        if c.key in disputed:
            counts["disputed"] += 1
        elif dup in seen:
            counts["repeat"] += 1
        else:
            seen.add(dup)
            if "NOISE" in c.kind[0].upper():
                counts["noise"] += 1
            else:
                clean.append(c)
    print("eligible", len(clean), dict(counts))
    return clean


def profile(call):
    gaps = [log(x/1e9) for x in call.gaps]
    center = fmean(gaps)
    return tuple(x-center for x in gaps)+(log(sum(call.gaps)/1e9),)


def discrepancy(q, p):
    return fmean((x-y)**2 for x, y in zip(q[:-1], p[:-1], strict=True)), (q[-1]-p[-1])**2


@dataclass
class Decision:
    call: Call
    outsider: bool
    # Name -> squared differences in relative gaps and duration.
    scores: dict

    def distances(self, mode):
        return {w: sqrt((0., a, b, a+b)[mode]) for w, (a, b) in self.scores.items()}

    def gap(self, mode):
        return min(self.distances(mode).values(), default=inf)

    def name(self, mode):
        values = self.distances(mode)
        best = min(values.values(), default=inf)
        tied = [w for w in values if abs(values[w]-best) <= 1e-12]
        return tied[0] if best <= LIMIT and len(tied) == 1 else None


@dataclass
class Trial:
    day: date
    unit: str
    key: int
    roster: set
    rows: list
    ignore: bool = False

    @property
    def positive(self):
        return any(x.outsider for x in self.rows)

    @property
    def mixed(self):
        return self.positive and any(not x.outsider for x in self.rows)

    def maxgap(self, mode):
        return max(x.gap(mode) for x in self.rows if x.scores or not self.ignore)


def recordings(entries, clean):
    dropped = Counter()
    trials = []
    for (day, unit, _), calls in sorted(groups(clean, lambda c: (c.day, c.unit, c.rec)).items()):
        def earlier(c):
            return c.unit == unit and 1 <= (day-c.day).days <= 30

        roster = {c.name for c in entries if earlier(c)}
        if len(roster) < 2:
            dropped[len(roster)] += 1
            continue
        library = defaultdict(dict)
        prior = groups(filter(earlier, clean), lambda c: (c.kind, c.name))
        for (kind, name), rows in prior.items():
            last = max(c.day for c in rows)
            library[kind][name] = tuple(map(fmean, zip(*(profile(c) for c in rows if c.day == last))))
        results = []
        for c in calls:
            scores = {w: discrepancy(profile(c), ref) for w, ref in library[c.kind].items()}
            results.append(Decision(c, c.name not in roster, scores))
        trials.append(Trial(day, unit, min(c.key for c in calls), roster, results))
    print("excluded REC, 0 and 1 candidates", dropped[0], dropped[1])
    return trials


def date_mean(items):
    daily = groups(items, lambda row: row[0])
    return fmean(fmean(v for d, v in group) for group in daily.values()) if daily else float("nan")


def rates(tests, mode, cut=LIMIT):
    return tuple(date_mean((t.day, (t.maxgap(mode) > cut) == pos) for t in tests if t.positive == pos)
                 for pos in (True, False))


def ceiling(tests, mode):
    # A larger cutoff can only reduce sensitivity and improve specificity.
    levels = sorted({-1., *(t.maxgap(mode) for t in tests if t.maxgap(mode) < inf)})
    feasible = [(threshold, rates(tests, mode, threshold)) for threshold in levels]
    return max((v for v in feasible if v[1][0] >= .75-1e-12), default=None)


def paired(tests, mode):
    def compare(score, control):
        return (score > control)+.5*(score == control)
    items = []
    for t in tests:
        if not t.mixed:
            continue
        g = groups(t.rows, lambda x: x.call.name)
        data = defaultdict(list)
        for z in g.values():
            data[z[0].outsider].append(fmean(x.gap(mode) > LIMIT for x in z))
        items.append((t.day, fmean(compare(a, b) for a, b in product(data[True], data[False]))))
    return date_mean(items)


def counts(tests, details):
    print("total trials, dates", len(tests), len({t.day for t in tests}))
    for label, part in (("returning", [t for t in tests if not t.positive]),
                        ("mixed", [t for t in tests if t.mixed]),
                        ("outside", [t for t in tests if t.positive and not t.mixed])):
        print(label, "REC, dates, groups, calls", len(part), len({t.day for t in part}),
              sum(len({x.call.name for x in t.rows}) for t in part), sum(len(t.rows) for t in part))
    for pos in (True, False):
        pop = [t for t in tests if t.positive == pos]
        print("class", pos, "REC, dates, units", len(pop), len({t.day for t in pop}),
              dict(Counter(t.unit for t in pop)))
        rows = [x for t in tests for x in t.rows if x.outsider == pos]
        print("outsider", pos, "calls, IDs, lack type, flag, correct names", len(rows),
              len({x.call.name for x in rows}), sum(not x.scores for x in rows),
              sum(x.gap(3) > LIMIT for x in rows), sum(x.name(3) == x.call.name for x in rows))
    for t in tests:
        if details or (t.maxgap(3) > LIMIT) != t.positive:
            print("REC", t.day, t.unit, t.key, "roster", len(t.roster), "mixed", t.mixed,
                  "outside", t.positive, "gaps", *(round(t.maxgap(m), 5) for m in range(4)))
        if details:
            for x in t.rows:
                print("call", x.call.key, x.call.kind[0], "outside", x.outsider, "gap", round(x.gap(3), 6),
                      "name", x.name(3), "right", x.name(3) == x.call.name)


def summarize(tests, label):
    print(label, len(tests))
    for m, name in enumerate(MODES):
        sens, spec = rates(tests, m)
        hits = Counter((t.positive, t.maxgap(m) > LIMIT) for t in tests)
        print(name, "hits, misses, false, true negatives", hits[True, True], hits[True, False],
              hits[False, True], hits[False, False], "date sens, spec, balanced, mixed",
              *[round(x, 5) for x in (sens, spec, (sens+spec)/2, paired(tests, m))])
        if m:
            print("cutoff ceiling", name, ceiling(tests, m))
    for field in ("day", "unit"):
        omitted = []
        for key in sorted({getattr(t, field) for t in tests}):
            keep = [t for t in tests if getattr(t, field) != key]
            actual = fmean(rates(keep, 3))
            omitted.append((actual-fmean(rates(keep, 0)), str(key), actual))
        print("omit", field, "gain vs type, omitted, balanced", min(omitted), max(omitted))


def challenges(trials, entries):
    before, seen = set(), set()
    mixed = [t for t in trials if t.mixed]
    for t in trials:
        for d in t.rows:
            if d.outsider:
                k = t.day, d.call.name
                seen.add(k)
                if any(c.name == d.call.name and (t.day-c.day).days > 30 for c in entries):
                    before.add(k)
    print("outsider ID-days", len(seen), "seen before this window", len(before))
    print("March 3 out", *[rates([t for t in trials if t.day.isoformat() != "2010-03-03"], m)
                            for m in (0, 3)])
    for mode in (0, 3):
        def alarms(t):
            return sum(x.gap(mode) > LIMIT for x in t.rows)

        def probability(t, n):
            size = len(t.rows)
            k = min(n, size)
            return 1-comb(size-alarms(t), k)/comb(size, k)

        def rank(x, y):
            a = alarms(x)*len(y.rows)
            b = alarms(y)*len(x.rows)
            return (a > b)+.5*(a == b)

        print("exposure", MODES[mode])
        for n in (1, 3):
            hit = date_mean((t.day, probability(t, n)) for t in trials if t.positive)
            spec = date_mean((t.day, 1-probability(t, n)) for t in trials if not t.positive)
            print("draw", n, hit, spec, (hit+spec)/2)
        print("fraction AUC", date_mean(
            (a.day, date_mean((b.day, rank(a, b)) for b in trials if not b.positive))
            for a in trials if a.positive))
        flags = Counter()
        shared = []
        for t in mixed:
            votes = {x.outsider for x in t.rows if x.gap(mode) > LIMIT}
            flags[True in votes, False in votes] += 1
            for kind, rows in groups(t.rows, lambda x: x.call.kind).items():
                if len({x.outsider for x in rows}) == 2:
                    shared.append((t.day, t.key, kind[0], [fmean(x.gap(mode) > LIMIT for x in rows
                                                               if x.outsider == pos) for pos in (True, False)]))
        print("mixed alarms (outside, returning)", dict(flags), "same types", shared)


def oracle(tests):
    """Hindsight optimum for a common monotone rejection rule, no grid.

    To keep one more hit, pick one triggering call in it. Reject every
    reference of that call, and every pair no better on either coordinate.
    The union of these sets is itself an allowed rule. Starting with ANY
    rule, doing this for each hit preserves all its hits and can only save
    false alarms. A larger rejection set for the same hit is redundant.
    """
    points = {(x.call.key, w): z for t in tests for x in t.rows for w, z in x.scores.items()}
    options = []
    required = {}
    for t in tests:
        required[t.key] = [{(x.call.key, w) for w in x.scores} for x in t.rows]
        if not t.positive or any(not x.scores for x in t.rows):
            continue  # every unsupported call already triggers
        costs = {}
        for x in t.rows:
            forced = frozenset(k for k, (a, b) in points.items()
                               if any(a >= u and b >= v for u, v in x.scores.values()))
            costs[forced] = x.call.key
        options.append([(frozenset(), None)] +
                       [(s, k) for s, k in costs.items() if not any(r < s for r in costs)])

    by_class = [[t for t in tests if t.positive == pos] for pos in (True, False)]
    best = None
    for selected in product(*options):
        rejected = frozenset().union(*(s for s, k in selected))
        flags = {k for k, calls in required.items() if any(c <= rejected for c in calls)}
        hit, spec = [date_mean((t.day, (t.key in flags) == t.positive) for t in rows)
                     for rows in by_class]
        key = ((hit+spec)/2, spec, hit)
        if best is None or key > best:
            best = key
            witnesses = [k for s, k in selected if k is not None]
            extras = [t.key for t in tests if t.key in flags and all(x.scores for x in t.rows)]
    baseline = fmean(rates(tests, 0))
    assert best[0]+1e-12 >= max(fmean(rates(tests, m)) for m in range(4))
    print("oracle balanced, spec, sens", best, "gain", best[0]-baseline,
          "triggers", witnesses, "extra REC alarms", extras)


def oracle_checks(tests):
    oracle(tests)
    print("omitting March 3")
    oracle([t for t in tests if t.day.isoformat() != "2010-03-03"])


def old_roster(entries, clean):
    # Old T-785 decisions were specific to one coda type.
    for kind in ("1+1+3", "5R1"):
        rows = [c for c in clean if c.kind == (kind, 5)]
        counts = Counter()
        for (d, u, _), series in groups(rows, lambda x: (x.day, x.unit, x.rec)).items():
            types = {x.name for x in rows if x.unit == u and 1 <= (d-x.day).days <= 30}
            any_kind = {x.name for x in entries if x.unit == u and 1 <= (d-x.day).days <= 30}
            if len(types) >= 2:
                for w in {x.name for x in series}-types:
                    counts[d.isoformat(), w in any_kind] += 1
        print("missing from type, actually in library", kind, dict(sorted(counts.items())))


def other_types(path, entries, clean):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != (
                "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
            raise ValueError("Unexpected edition of DominicaCodas.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        cross = {int(r["codaNUM2018"]): r for r in csv.DictReader(f)}
    labels, changed = {}, Counter()
    for c in entries:
        r = cross[c.key]
        assert r["IDN"] == c.name and r["Unit"] == c.unit
        assert int(r["nClicks"]) == c.kind[1] and datetime.strptime(r["Date"], "%d/%m/%Y").date() == c.day
        assert c.gaps == tuple(round(1e9*float(r[f"ICI{i}"])) for i in range(1, c.kind[1]))
        s = r["CodaType"]
        labels[c.key] = s
        if ("NOISE" in s.upper()) != (c.kind[0].upper() == "NOISE"):
            changed[c.kind[0], s] += 1
    print("agreed on keys, dates, names, unit, count and gaps", len(labels), "noise changes", dict(changed))
    both = [c for c in clean if "NOISE" not in labels[c.key].upper()]
    relabeled = [c._replace(kind=(labels[c.key], c.kind[1])) for c in entries]
    return (("intersection", both), ("S01", screen(relabeled)))


def main(path, details, cross):
    entries = catalog(path)
    clean = screen(entries)
    tests = recordings(entries, clean)
    counts(tests, details)
    summarize(tests, "all recordings")
    supported = [Trial(t.day, t.unit, t.key, t.roster, [x for x in t.rows if x.scores])
                 for t in tests if any(x.scores for x in t.rows)]
    summarize(supported, "supported calls only, regroup truth")
    fixed = [Trial(t.day, t.unit, t.key, t.roster, t.rows, True) for t in tests if any(x.scores for x in t.rows)]
    # Keep the original target even if only the returning calls have a reference.
    print("ignore unsupported calls, keep original target", len(fixed),
          rates(fixed, 3), "ceiling", ceiling(fixed, 3))
    challenges(tests, entries)
    oracle_checks(tests)
    old_roster(entries, clean)
    if cross:
        for label, subset in other_types(cross, entries, clean):
            print("alternative", label, "retained", len(subset))
            alt = recordings(entries, subset)
            counts(alt, details)
            summarize(alt, label)
            challenges(alt, entries)
            oracle_checks(alt)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook", type=Path)
    p.add_argument("--cross", type=Path, help="S01 DominicaCodas.csv")
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    main(args.workbook, args.details, args.cross)
