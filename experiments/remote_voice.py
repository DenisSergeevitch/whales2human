"""T-166. Recognize a caller from a different recorder. See remote-voice-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import mean, median

MS = 1_000_000  # nanoseconds
S = 1000*MS
DEV = {"106", "114", "119", "061", "078", "085", "090"}
CALLS = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {CALLS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899"}


def read(root, name):
    f = root / name
    if sha256(f.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Check version of {name}")
    with f.open(newline="") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def pulse(s):
    v = float(s or 0)
    return round(v*MS) if isfinite(v) and 0 < v < 65535 else None


@dataclass
class Call:
    row: int
    tag: str
    time: int
    gaps: tuple
    name: str
    focal: bool
    first: int | None
    three: int | None


def load(root, later):
    names = {r["codanum"]: r["whale"] for _, r in read(root, "codamd.csv")
             if r["focal"] == "True" and r["whale"]}
    data, flow = defaultdict(list), defaultdict(Counter)
    for i, r in read(root, CALLS):
        tag = r["Tag"][2:]
        if not later and tag[:3] not in DEV:
            continue
        day = date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(tag[:3])-1)
        n = flow[day]
        length = int(float(r["nClicks"]))
        n["series"] += 1
        n["reported_clicks"] += length
        if not 4 <= length <= 41:
            n["length"] += 1
            continue
        gaps = tuple(round(float(r[f"ICI{k}"] or 0)*S) for k in range(1, length))
        if min(gaps) <= 0 or r["Focal"] not in ("0.0", "1.0"):
            n["invalid"] += 1
            continue
        focal = r["Focal"] == "1.0"
        name = names.get(r["codaNUM2018"], "")
        if not focal or name != r["Name"] or r["IDN"] in ("0", "9999", ""):
            name = ""
        ipi = [pulse(r[f"IPI{k}"]) for k in (1, 2, 3)]
        data[day].append(Call(i, tag, round(float(r["TsTo"])*S), gaps, name, focal,
                              ipi[0], median(ipi) if all(ipi) else None))
    return data, flow


def distance(a, b):
    return max(abs(x-y) for x, y in zip(a.gaps, b.gaps, strict=True))


def pairs(calls, flow):
    """Match independently of pulses. Neither the query nor its copy trains a template."""
    focal = defaultdict(list)
    for c in calls:
        if c.focal:
            focal[len(c.gaps)].append(c)
    candidates = {c.row: [f for f in focal[len(c.gaps)] if f.tag != c.tag
                          and distance(c, f) <= 2*MS] for c in calls}
    credit, reverse = [], Counter()
    for c in calls:
        hits = candidates[c.row]
        if not c.focal:
            reverse.update((c.tag, f.row) for f in hits)
        elif hits:
            flow["disputed"] += 1
        elif not c.name:
            flow["no_name"] += 1
        else:
            credit.append(c)
    groups = defaultdict(list)
    for c in calls:
        if c.focal:
            continue
        hits = candidates[c.row]
        if not hits:
            flow["no_match"] += 1
        elif len(hits) != 1 or reverse[c.tag, hits[0].row] != 1:
            flow["ambiguous"] += 1
        elif not hits[0].name or candidates[hits[0].row]:
            flow["bad_credit"] += 1
        else:
            groups[c.tag, hits[0].tag].append((c, hits[0]))

    unique = {}
    for group in groups.values():
        if len(group) < 4:
            flow["short_clock"] += len(group)
            continue
        for c, f in group:
            offset = median(x.time-y.time for x, y in group if x is not c)
            residual = c.time-f.time-offset
            for shift in (-30, 30):
                if abs(residual+shift*S) <= S:
                    flow[f"shift{shift}"] += 1
            if abs(residual) > S:
                flow["clock_miss"] += 1
                continue
            if f.row in unique:
                flow["extra_view"] += 1
                old = unique[f.row][0]
                if (old.tag, old.row) <= (c.tag, c.row):
                    continue
            tight = abs(residual) <= 50*MS and distance(c, f) <= MS//5
            unique[f.row] = (c, f, tight)
    flow["reference_rows"] = len(credit)
    flow["remote"] = len(unique)
    return credit, list(unique.values())


def enroll(refs, days):
    library = defaultdict(list)
    for day in sorted(days):
        values = defaultdict(list)
        for f in refs[day]:
            if f.three is not None:
                values[f.name].append(f.three)
        for name, v in values.items():
            if len(v) >= 5:
                library[name].append(median(v))
    return {name: median(v) for name, v in library.items()}


def identify(query, library, force=False):
    if query is None or not library:
        return "-"
    ranked = sorted((abs(query-v), name) for name, v in library.items())
    best, name = ranked[0]
    second = ranked[1][0] if len(ranked) > 1 else float("inf")
    if best == second:
        return "-"
    if force or (best <= MS//20 and second >= MS//10):
        return name
    return "-"


@dataclass
class Trial:
    day: date
    name: str
    known: bool
    guess: str


def rates(trials):
    """Date-equal recall, false names among strangers, precision and balanced accuracy."""
    by_day = defaultdict(Counter)
    for t in trials:
        n = by_day[t.day]
        n["known" if t.known else "absent"] += 1
        n["right"] += t.guess == t.name
        n["false"] += not t.known and t.guess != "-"
        n["issued"] += t.guess != "-"

    def rate(a, b):
        v = [n[a]/n[b] for n in by_day.values() if n[b]]
        return mean(v) if v else None

    rec, false = rate("right", "known"), rate("false", "absent")
    ba = (rec+1-false)/2 if None not in (rec, false) else None
    return rec, false, rate("right", "issued"), ba


def fmt(values):
    return " ".join("-" if x is None else f"{x:.5f}" for x in values)


def show(label, trials):
    known = sum(t.known for t in trials)
    hit = sum(t.name == t.guess for t in trials)
    issued = sum(t.guess != "-" for t in trials)
    wrong = sum(not t.known and t.guess != "-" for t in trials)
    print(label, f"{hit}/{known}", f"{wrong}/{len(trials)-known}",
          issued, len(trials)-issued, fmt(rates(trials)))


def sensitivity(trials):
    for known in (True, False):
        group = [t for t in trials if t.known == known]
        print("known" if known else "absent", len(group), "names", len({t.name for t in group}),
              "dates", len({t.day for t in group}))
    for attr in ("day", "name"):
        subsets = [rates([t for t in trials if getattr(t, attr) != key])
                   for key in sorted({getattr(t, attr) for t in trials})]
        for metric, values in zip(("recall", "false", "precision", "balanced"), zip(*subsets)):
            v = [x for x in values if x is not None]
            print("omit", attr, metric, f"{len(v)}/{len(subsets)}",
                  fmt((min(v), max(v))) if v else "-")


def score(label, days, refs, links, training, details):
    results = defaultdict(list)
    print(label, "hit/known false/absent issued abstain recall false_rate precision balanced")
    for day in sorted(days):
        pool = training - {day}
        library = enroll(refs, pool)
        past = enroll(refs, {d for d in pool if d < day})
        print("date", day, "templates", len(library), "past", len(past))
        current = []
        for c, f, tight in links[day]:
            known = f.name in library
            guess = identify(c.three, library)
            t = Trial(day, f.name, known, guess)
            current.append(t)
            results["remote"].append(t)
            if tight:
                results["tight"].append(t)
            removed = {k: v for k, v in library.items() if k != f.name}
            alt = {"nearest": identify(c.three, library, True),
                   "one": identify(c.first, library), "source": identify(f.three, library),
                   "silent": "-"}
            for model, p in alt.items():
                results[model].append(Trial(day, f.name, known, p))
            without = identify(c.three, removed)
            if known:
                results["removed"].append(Trial(day, f.name, False, without))
            earlier = identify(c.three, past)
            results["past"].append(Trial(day, f.name, f.name in past, earlier))
            if details:
                print("case", day, c.row, f.row, f.name, int(known), guess, alt["nearest"],
                      alt["one"], alt["source"], without, earlier, int(tight), int(c.three is None))
        show("remote", current)
        for f in refs[day]:
            guess = identify(f.three, library)
            results["focal"].append(Trial(day, f.name, f.name in library, guess))
            if details:
                print("focal_case", day, f.row, f.name, int(f.name in library), guess)
    for mode in ("remote", "tight", "nearest", "one", "source", "silent", "removed", "past", "focal"):
        show(label+"-"+mode, results[mode])
    sensitivity(results["remote"])


def possible(library):
    # A nonempty acceptance region includes a boundary of a closed interval.
    edges = {v+d for v in library.values() for d in (-100000, -50000, 50000, 100000)}
    return {identify(q, library) for q in edges} - {"-"}


def italy(root):
    """Separate photo-ID stress test, no coda or sequence interpretation."""
    rows = []
    with (root / "poster_ipi.txt").open() as stream:
        for line in stream:
            year, name, key, ipi = line.split()
            value = Decimal(ipi.replace(",", "."))*100
            if value != int(value):
                raise ValueError("Check IPI precision")
            rows.append((int(year), name, int(key), int(value)))
    canonical = "".join(f"{y},{n},{k},{v}\n" for y, n, k, v in sorted(rows))
    if sha256(canonical.encode()).hexdigest() != (
            "914bc368068df9d3e132236bd933dcb1d7edd6360bb47ee5dd1a145b688e6a88"):
        raise ValueError("Check the first four fields of Tables 1 and 2")
    series = defaultdict(list)
    for year, name, _, v in rows:
        series[year, name].append(v*10000)
    print("Italy: year name size correct wrong abstain nearest_correct removed_false")
    names = ("Norma", "Brunone")
    for year in (2005, 2006):
        library = {name: median(median(series[y, name]) for y in range(2004, year))
                   for name in names}
        for name in names:
            other = {k: v for k, v in library.items() if k != name}
            for size in (1, 3):
                queries = [median(c) for c in combinations(series[year, name], size)]
                calls = Counter(identify(q, library) for q in queries)
                nearest = sum(identify(q, library, True) == name for q in queries)
                wrong = sum(identify(q, other) != "-" for q in queries)
                print("Italy", year, name, size, calls[name], len(queries)-calls[name]-calls["-"],
                      calls["-"], nearest, wrong)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--italy", action="store_true", help="also read poster_ipi.txt")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data, flow = load(args.root, args.later)
    refs, links, training = {}, {}, set()
    for day in sorted(data):
        if data[day][0].tag[:3] in DEV:
            training.add(day)
        refs[day], links[day] = pairs(data[day], flow[day])
        print("flow", day, dict(flow[day]))
    score("dev", training, refs, links, training, args.details)
    if args.later:
        score("later", set(data)-training, refs, links, training, args.details)
        library = enroll(refs, training)
        reachable = possible(library)
        print("later roster, blocked", sorted(set(library)-reachable))
        print("later roster, reachable", sorted(reachable))
        if args.details:
            for name, value in sorted(library.items()):
                gap, rival = min((abs(value-v), k) for k, v in library.items() if k != name)
                print("rival", name, rival, "separation_ms", gap/MS)
    if args.italy:
        italy(args.root)


if __name__ == "__main__":
    main()
