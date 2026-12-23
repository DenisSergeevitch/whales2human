"""T-785. What do the 30-day coda comparisons need to know?"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import exp, fsum
from pathlib import Path
from runpy import run_path
from statistics import fmean

# Share screening and original comparisons without adding an import path.
base = run_path(str(Path(__file__).with_name("duet.py")))
distance, features, grouped = (base[key] for key in ("distance", "features", "grouped"))
EPS = 1e-12


def minimum(options):
    costs = list(options)
    best = min(cost for cost, _ in costs)
    return [value for cost, value in costs if cost <= best+EPS]


def vote(profile, candidates):
    return minimum((distance(profile, value), w) for w, value in candidates.items())


def mean(rows):
    return tuple(map(fmean, zip(*rows)))


def pairs(tests, vectors, details, eligible):
    def weeks(t):
        return (t[2].day-t[1].day).days

    sample = [t for t in tests if weeks(t) <= 30]
    for lo, hi in [(1, 7), (8, 30), (31, float("inf")), (1, 30)]:
        rows = [t for t in tests if lo <= weeks(t) <= hi]
        print("days", lo, hi, "comparisons, pairs, dates", len(rows), len({p for p, _, _ in rows}),
              len({b.day for _, _, b in rows}), "spacing and duration hits",
              *(sum(base["point"](*t, m) for t in rows) for m in (0, 1)))
    dates = grouped(sample, lambda t: t[2].day)
    # Permute complete dated rosters.
    blocks = sorted({s.block for _, a, b in sample for s in (a, b)})
    choices = [[dict(zip(r, p)) for p in permutations(r)] for _, _, r in blocks]
    n = tail = 0
    for combo in product(*choices):
        rename = dict(zip(blocks, combo))
        tail += all(base["point"](*t, 1, rename) == 1 for t in sample)
        n += 1
    print("duration perfect under relabeling", tail, "/", n)
    recent = {(d, u): refs for d, u, _, _, refs in eligible}
    for p, _, target in sample:
        refs = recent[target.day, target.block[1]]
        # point() only reads profiles when there is no relabeling.
        updated = base["Session"](None, (), {}, refs)
        print("latest per name, spacing and duration", target.day, p,
              *(base["point"](p, updated, target, m) for m in (0, 1)))

    def assess(pair, before, after, mode):
        library = {w: before.profiles[w][mode] for w in pair}
        a, b = pair
        calls = {w: [vectors[k][mode] for k in after.keys[w]] for w in pair}
        both = []
        single = []
        for x, y in product(calls[a], calls[b]):
            direct = distance(x, library[a])+distance(y, library[b])
            swap = distance(x, library[b])+distance(y, library[a])
            both.append(.5+.5*base["sign"](swap-direct))
        for w in pair:
            winners = [vote(v, library) for v in calls[w]]
            single.append(fmean((w in z)/len(z) for z in winners))
        return base["point"](pair, before, after, mode), fmean(both), fmean(single)

    for mode in (0, 1):
        rows = {d: mean(assess(*t, mode) for t in g) for d, g in dates.items()}
        if details:
            for d, scores in rows.items():
                print("pairs", mode, d, *scores)
        print("mode", mode, "group, joint draw, single", *mean(rows.values()))
        omit = [fmean(x[2] for d, x in rows.items() if d != key) for key in rows]
        print("omit target, single", min(omit), max(omit))


def records(sections, vectors, details):
    def profile(keys):
        return tuple(mean(vectors[k][m] for k in keys) for m in (0, 1))

    def success(scores, truth):
        leaders = {w for w in scores if scores[w] == max(scores.values())}
        return len(truth & leaders)/len(truth)/len(leaders)

    def durations(groups):
        return {w: round(1000*exp(v[1][0]), 1) for w, v in groups.items()}

    controls, eligible = [], []
    counts = Counter()
    calls = total = 0
    for (date, unit, _), groups in sorted(sections.items()):
        history = defaultdict(lambda: defaultdict(list))
        for (past, other, _), observed in sections.items():
            if unit == other and 1 <= (date-past).days <= 30:
                for w, keys in observed.items():
                    history[w][past].extend(keys)
        counts[min(len(history), 2)] += 1
        if len(history) >= 2:
            refs = {w: profile(rows[max(rows)]) for w, rows in history.items()}
            queries = {w: profile(keys) for w, keys in groups.items()}
            truth = groups.keys() & refs.keys()
            if truth:
                controls.append((date, (success({w: max(g) for w, g in history.items()}, truth),
                                        success({w: sum(map(len, g.values())) for w, g in history.items()}, truth))))
            key = min(map(min, groups.values()))
            eligible.append((date, unit, key, queries, refs))
            total += sum(map(len, groups.values()))
            calls += sum(len(groups[w]) for w in truth)
            if details:
                print("duration ms", date, key, "library", durations(refs), "query", durations(queries))
    print("candidates 0/1/2+", *map(counts.get, range(3)), "calls, returning", total, calls)
    print("most recent, most calls", *summarize(controls))
    return eligible


def match(queries, refs, k, mode, rule):
    if rule == "alone":
        lib = {w: v[mode] for w, v in refs.items()}
        choices = [vote(x[mode], lib) for x in queries.values()]
        return [dict(zip(queries, names)) for names in product(*choices)]
    # The names on the query side are used only as keys to distinguish
    # rows. Every injective assignment gets the same chance in a tie.
    def options():
        for keys in combinations(queries, k):
            for names in permutations(refs, k):
                mapping = dict(zip(keys, names))
                yield fsum(distance(queries[w][mode], refs[r][mode]) for w, r in mapping.items()), mapping

    return minimum(options())


def summarize(rows):
    return mean(mean(v for day, v in group) for group in grouped(rows, lambda r: r[0]).values())


def preference(tests):
    # Best ranking within each unit fixed over all dates. Only returners
    # contribute. Each recording gets its share of one target date.
    tests = [t for t in tests if t[3].keys() & t[4].keys()]
    dates = Counter(t[0] for t in tests)
    total = 0
    for group in grouped(tests, lambda t: t[1]).values():
        ids = sorted({w for _, _, _, _, refs in group for w in refs})
        total += max(fsum((min(refs, key=order.index) in q)/len(q.keys() & refs.keys())/dates[d]
                          for d, _, _, q, refs in group) for order in permutations(ids))
    print("best fixed name preference, alone", total/len(dates))


def compare(tests, mode, rule, details):
    positive, negative, complete = [], [], []
    returns = missing = right = errors = 0
    ids = set()
    for day, unit, key, q, refs in tests:
        truth = q.keys() & refs.keys()
        k = len(truth)
        if rule in ("roster", "remove"):
            if k < 2:
                continue
            q = {w: q[w] for w in sorted(truth)}
            if rule == "roster":
                refs = {w: refs[w] for w in q}
        guesses = match(q, refs, k, mode, rule)
        absent = q.keys()-truth
        hits = fmean(sum(p.get(w) == w for w in truth) for p in guesses)
        false = fmean(len(p.keys() & absent) for p in guesses)
        full = fmean(p == {w: w for w in truth} for p in guesses)
        if k:
            baseline = 1/len(refs) if rule == "alone" else k/(len(q)*len(refs))
            positive.append((day, (hits/k, baseline)))
        if absent:
            negative.append((day, (false/len(absent),)))
        complete.append((day, (full,)))
        ids.update(truth)
        returns += k
        missing += len(absent)
        right += hits
        errors += false
        if details:
            print("rec", mode, rule, day, unit, key, "roster", sorted(refs), "queries", sorted(q),
                  "mappings", guesses)
    print(rule, mode, "right", right, "/", returns, "false", errors, "/", missing,
          "entire REC", sum(v[0] for d, v in complete), "/", len(complete))
    dates = {d for d, v in positive}
    if positive:
        print("dates and IDs with returns", len(dates), len(ids), "date mean, uniform", *summarize(positive))
    if len(dates) > 1:
        def advantage(key):
            a, b = summarize([(d, v) for d, v in positive if d != key])
            return a-b
        print("minimum advantage omitting a date", min(map(advantage, dates)))
    if negative:
        print("date mean false on missing", *summarize(negative))
    if complete:
        print("date mean entire REC", *summarize(complete))


def main(root, details):
    marks = base["historical"](root)
    vectors = {k: features(row[-1]) for k, row in marks.items()}
    for kind in (base["MAIN"], "5R1"):
        _, tests = base["sessions"](marks, kind, 2*base["MS"])
        sections, _ = base["historical_sections"](marks, kind, 2*base["MS"])
        eligible = records(sections, vectors, details)
        pairs(tests, vectors, details, eligible)
        print("recordings", len(eligible), "/", len(sections), "mode 0 spacing, 1 duration")
        preference(eligible)
        for rule in ("roster", "remove", "count", "alone"):
            for mode in (0, 1):
                compare(eligible, mode, rule, details)
        print("same recordings with two or more returning groups")
        shared = [t for t in eligible if len(t[3].keys() & t[4].keys()) >= 2]
        for mode in (0, 1):
            for rule in ("count", "alone"):
                compare(shared, mode, rule, False)
            for unit, group in grouped(eligible, lambda t: t[1]).items():
                print("unit", unit)
                compare(group, mode, "alone", False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
