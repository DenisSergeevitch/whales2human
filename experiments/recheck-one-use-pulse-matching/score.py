"""Replay T-2933 and test exclusive matching on its later-minute panel."""
import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean


DIGESTS = {
    "voices": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "delays": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
    "decisive-A": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
    "decisive-B": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33",
}
CHANNELS = ("A1", "A2", "A3", "C", "B1", "B2", "B3")
LAGS = (60, 120, 180)
STAGES = ("queries", "mutual", "clear reference", "three", "angles", "offered")
DOMINANT = {"2023-11-25", "2023-12-06", "2023-12-08"}


def read(directory, name):
    path = directory / f"{name}.csv.gz"
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected SHA-256: {path}")
    with gzip.open(path, "rt", encoding="ascii", newline="") as stream:
        yield from csv.DictReader(stream)


def number(text, scale=1000):
    if not text or text.lower() == "nan":
        return None
    value = Decimal(text) * scale
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError(f"Unexpected precision: {text}")
    return int(value)


def key(row):
    return number(row["time"], 1), row["site"], number(row["way"])


@dataclass(frozen=True)
class Train:
    line: int
    time: int
    site: str
    way: int
    night: str
    voice: int | None
    delays: tuple

    @property
    def key(self):
        return self.time, self.site, self.way


def load(directory):
    groups = defaultdict(list)
    all_keys = Counter()
    for line, pair in enumerate(zip(read(directory, "voices"), read(directory, "delays"),
                                    strict=True), 2):
        voice, delays = pair
        time, site, way = key(voice)
        if (time, site, way) != key(delays):
            raise ValueError(f"Voice and delay keys differ on line {line}")
        night = datetime.fromtimestamp(time - 12 * 3600, timezone.utc).date().isoformat()
        if not (time % 86400 < 14400 or time % 86400 >= 72000) or not (
            "2023-11-21" <= night <= "2023-12-15" or "2023-12-29" <= night <= "2024-01-10"
        ):
            raise ValueError(f"Outside the spent evenings on line {line}")
        all_keys[time, site, way] += 1
        if number(voice["share"]) >= 300:
            continue
        spacing, quality = number(voice["voice"]), number(voice["quality"])
        clear = spacing is not None and spacing > 5750 and quality is not None and quality >= 2000
        groups[site, time].append(Train(
            line, time, site, way, night, spacing if clear else None,
            tuple(number(delays[channel], 100) for channel in CHANNELS),
        ))

    clicks = {}
    ambiguous = set()
    for site in ("A", "B"):
        for row in read(directory, f"decisive-{site}"):
            tag = key(row)
            if tag[1] != site:
                raise ValueError(f"Unexpected site in decisive-{site}")
            entry = tag, row["hydrophone"]
            if entry in clicks or all_keys[tag] != 1:
                ambiguous.add(entry)
            clicks[entry] = tuple(number(t, 10) for t in row["clicks"].split())
    return groups, {entry: times for entry, times in clicks.items() if entry not in ambiguous}


def angle(a, b):
    return abs((a.way - b.way + 180000) % 360000 - 180000)


def neighbors(train, group):
    return [row for row in group if angle(train, row) <= 2000]


def references(q, current, groups):
    deepest = 0
    for lag in LAGS:
        earlier = groups.get((q.site, q.time - lag), ())
        near = neighbors(q, earlier)
        if len(near) != 1:
            continue
        i, = near
        if i.night != q.night or neighbors(i, current) != [q]:
            continue
        deepest = max(deepest, 1)
        if i.voice is None:
            continue
        deepest = max(deepest, 2)
        choices = []
        for j, k in permutations((r for r in earlier if r != i and r.voice is not None), 2):
            deepest = max(deepest, 3)
            a, b = angle(i, j), angle(i, k)
            if min(a, b, angle(j, k)) < 5000:
                continue
            deepest = max(deepest, 4)
            if min(abs(i.voice - j.voice), abs(k.voice - j.voice)) >= 100:
                choices.append(((a, b, j.line, k.line), (i, j, k)))
        if choices:
            return 5, min(choices)[1]
    return deepest, None


def separated(refs):
    for a, b in combinations(refs, 2):
        shared = sorted(x - y for x, y in zip(a.delays, b.delays) if x is not None and y is not None)
        if len(shared) < 4 or any(y - x <= 150 for x, y in zip(shared, shared[2:])):
            return False
    return True


def overlapping(refs, clicks):
    counts = []
    for digit in "123":
        channel = refs[0].site + digit
        trains = [clicks.get((r.key, channel)) for r in refs]
        if not all(trains):
            continue
        lo, hi = max(map(min, trains)), min(map(max, trains))
        counts.append(min(sum(lo < t < hi for t in track) for track in trains))
    return len(counts) >= 2, sum(n >= 5 for n in counts) >= 2


def cost_lines(q, current, refs):
    """Find each cardinality's least edge cost and all its focal outcomes."""
    options = {0: (0, {0})}
    for k in range(1, min(len(current), len(refs)) + 1):
        best = None
        focal = set()
        for chosen in combinations(refs, k):
            for ordered in permutations(current, k):
                total = sum(abs(row.voice - ref.voice) for row, ref in zip(ordered, chosen))
                edge = next((ref.line for row, ref in zip(ordered, chosen) if row == q), 0)
                if best is None or total < best:
                    best, focal = total, {edge}
                elif total == best:
                    focal.add(edge)
        options[k] = best, focal
    return options


def decision(lines, penalty):
    prices = {k: distance - k * penalty for k, (distance, _) in lines.items()}
    best = min(prices.values())
    outcomes = set().union(*(lines[k][1] for k, price in prices.items() if price == best))
    return next(iter(outcomes)) if len(outcomes) == 1 else 0


def breakpoints(problem):
    for lo, hi in combinations(problem, 2):
        cross = Fraction(problem[hi][0] - problem[lo][0], hi - lo)
        if cross >= 0:
            yield cross


@dataclass(frozen=True)
class Case:
    q: Train
    refs: tuple
    current: tuple
    exclusive: tuple
    independent: tuple
    delay: bool
    covered: bool
    overlap: bool
    replacement: str


def cases(groups, clicks):
    coverage = Counter()
    result = []
    for current in groups.values():
        clear = tuple(row for row in current if row.voice is not None)
        for q in clear:
            stage, refs = references(q, current, groups)
            coverage.update(STAGES[:stage + 1])
            if refs is None:
                continue
            i, j, k = refs
            pairs = ((i, j), (k, j))
            next_k = neighbors(k, current)
            replacement = "no unique continuation"
            if len(next_k) == 1 and neighbors(next_k[0], groups[k.site, k.time]) == [k]:
                sibling, = next_k
                if sibling != q:
                    replacement = "clear continuation" if sibling in clear else "unreadable continuation"
            covered, simultaneous = overlapping(refs, clicks)
            result.append(Case(
                q, refs, clear, tuple(cost_lines(q, clear, pair) for pair in pairs),
                tuple(cost_lines(q, (q,), pair) for pair in pairs),
                separated(refs), covered, simultaneous, replacement,
            ))
    return dict(coverage), sorted(result, key=lambda c: c.q.line)


def published(case):
    q, (i, j, k) = case.q, case.refs
    a, b, c = (abs(q.voice - r.voice) for r in (i, j, k))
    if min(a, b) > 100 or a == b:
        with_i = 0
    else:
        with_i = i.line if a < b else j.line
    if min(b, c) > 100:
        return with_i, 0
    return with_i, k.line if c < b else j.line if b < c else -1


def assignments(case, method, penalty=100):
    if method == "published":
        return published(case)
    return tuple(decision(problem, penalty) for problem in getattr(case, method))


def fixed(rows, method):
    counts = Counter()
    for case in rows:
        present, absent = assignments(case, method)
        i = case.refs[0].line
        counts["correct"] += present == i
        counts["wrong"] += present not in (0, i)
        counts["abstain"] += present == 0
        counts["false"] += absent != 0
        counts["joint"] += present == i and absent == 0
    return dict(counts)


def frontier(rows, method):
    problems = [getattr(case, method) for case in rows]
    ends = sorted({Fraction(0)} | {end for pair in problems for p in pair for end in breakpoints(p)})
    penalties = set(ends) | {(a + b) / 2 for a, b in zip(ends, ends[1:])} | {ends[-1] + 1}
    attainable = {}
    for p in sorted(penalties):
        correct = false = 0
        for case, (present, absent) in zip(rows, problems):
            correct += decision(present, p) == case.refs[0].line
            false += decision(absent, p) != 0
        attainable.setdefault((correct, false), str(p))
    best = max((a for a in attainable if a[1] <= len(rows) // 10), key=lambda a: (a[0], -a[1]))
    return {"bound": list(best), "example_penalty_thousandths": attainable[best],
            "pairs": sorted([correct, false] for correct, false in attainable)}


def panel(rows):
    return {
        "N": len(rows),
        "fixed": {method: fixed(rows, method) for method in ("published", "independent", "exclusive")},
    }


def changes(rows):
    counts = Counter()
    for case in rows:
        baseline, treatment = assignments(case, "independent"), assignments(case, "exclusive")
        i = case.refs[0].line
        counts["correct gained"] += baseline[0] != i and treatment[0] == i
        counts["correct lost"] += baseline[0] == i and treatment[0] != i
        counts["false rescued"] += baseline[1] != 0 and treatment[1] == 0
        counts["false introduced"] += baseline[1] == 0 and treatment[1] != 0
    return dict(counts)


def report(rows, coverage):
    nights = sorted({case.q.night for case in rows})
    guarded = [case for case in rows if case.delay and case.overlap]
    subsets = {"all": rows, "guard": guarded}
    fixed_panels = {name: panel(group) for name, group in subsets.items()}
    for night in nights:
        fixed_panels[night] = panel([case for case in rows if case.q.night == night])
        fixed_panels["omit " + night] = panel([case for case in rows if case.q.night != night])
    fixed_panels["omit dominant three"] = panel([case for case in rows if case.q.night not in DOMINANT])
    means = {
        method: [mean(fixed_panels[night]["fixed"][method][item] / fixed_panels[night]["N"]
                      for night in nights) for item in ("correct", "false")]
        for method in ("published", "independent", "exclusive")
    }
    mechanisms = {}
    for mechanism in sorted({case.replacement for case in rows}):
        group = [case for case in rows if case.replacement == mechanism]
        mechanisms[mechanism] = {"N": len(group), **changes(group)}
    vectors = [
        [case.q.line, *(ref.line for ref in case.refs),
         *assignments(case, "independent"), *assignments(case, "exclusive"),
         case.delay and case.overlap]
        for case in rows
    ]
    bounds = {
        name: {method: frontier(group, method) for method in ("independent", "exclusive")}
        for name, group in subsets.items()
    }
    return {
        "coverage": coverage,
        "guards": {"delay": sum(case.delay for case in rows),
                   "click coverage": sum(case.covered for case in rows),
                   "overlap": sum(case.overlap for case in rows), "intersection": len(guarded)},
        "siblings": dict(Counter(len(case.current) - 1 for case in rows)),
        "panels": fixed_panels,
        "night_means_correct_false": means,
        "changes": {"all": changes(rows), **mechanisms},
        "frontiers": bounds,
        "case_checks": vectors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--json", action="store_true", help="include every focal label and attainable pair")
    args = parser.parse_args()
    coverage, rows = cases(*load(args.input))
    result = report(rows, coverage)
    if not args.json:
        del result["case_checks"]
        for methods in result["frontiers"].values():
            for value in methods.values():
                del value["pairs"]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
