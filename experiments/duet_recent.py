"""T-785. Short returns in Dickson (2020) and Bøttcher et al. (2018).

Read the original PDF figures locally. A Visit is a period estimate
in New Zealand or one recording in Dominica. Distances are microseconds.
The first reference in a scored comparison is the true ID. In open
libraries that ID may be missing, so choose() uses only distance.
"""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import permutations, product
from math import ceil, floor
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import pdfplumber

SHA = "750fbc665793f6f5e9f8ebff0be584c84836a90bc19fed525e4eda22b191ca1c"
IDS = "HL140 LNL160 HL160 MTB170 HL250 NN20".split()
LIMIT = 200  # microseconds


class Visit(NamedTuple):
    name: str
    number: int  # one-based period in the panel
    t: int       # elapsed hundredths of a year, or field year in Dominica
    ipi: int

    def label(self):
        return f"{self.name}.{self.number}"


def read_panels(page, tables):
    # Each panel has its own axes. Ticks 0-20 years and 13.5-16 m.
    letters = [w["text"] for w in page.extract_words() if w["text"] in IDS]
    assert letters == IDS
    xaxes = [s for s in page.lines if s["width"] > 140]
    yaxes = [s for s in page.lines if s["height"] > 100]
    circles = [s for s in page.curves if len(s["pts"]) == 5 and 2.6 < s["width"] < 2.7]
    rows = {s[0]: s for table in tables for line in table.extract_text().splitlines()
            if len(s := line.split()) == 9 and s[0][-1].isdigit() and s[0][0].isupper()}
    assert len(rows) == 37 and set(IDS) <= rows.keys()
    histories, marks = {}, {}
    n = 0
    for w, xaxis, yaxis in zip(IDS, xaxes, yaxes, strict=True):
        by_time = defaultdict(list)
        for point in circles:
            x = (point["x0"]+point["x1"])/2
            y = (point["top"]+point["bottom"])/2
            if abs(x-xaxis["x0"]-xaxis["width"]/2) > 91 or not 0 < xaxis["top"]-y < 131:
                continue
            time = 2000*(x-xaxis["x0"])/xaxis["width"]
            length = 13.5+2.5*(yaxis["bottom"]-y)/yaxis["height"]
            by_time[round(time)].append(1000*(length-7.387)/1.056)
            n += 1
        seq = [Visit(w, i, t, round(fmean(values)))
               for i, (t, values) in enumerate(sorted(by_time.items()), 1)]
        assert seq[0].t == 0
        histories[w] = seq
        marks.update({v: [round(y) for y in by_time[v.t]] for v in seq})
        # Table 4.1 lists endpoints, not necessarily the seasonal means.
        _, count, years, first, last = rows[w][:5]
        errors = [min(abs(y-round(float(value)*1000)) for y in marks[v])
                  for v, value in [(seq[0], first), (seq[-1], last)]]
        assert max(errors) <= 6
        print("table", w, "n", count, "years table/plot", years, seq[-1].t/100,
              "nearest endpoint differences us", *errors)
        print(w, "marks", sum(map(len, by_time.values())), "periods", len(seq),
              "largest within-period range us", round(max(max(g)-min(g) for g in by_time.values())))
    assert n == len(circles) == 162
    endpoints = {w: [Visit(w, 1, 0, round(float(s[3])*1000)),
                     Visit(w, 2, round(float(s[2])*100), round(float(s[4])*1000))]
                 for w, s in rows.items() if w not in IDS}
    return histories, marks, endpoints


def calendar(page, histories, allowance, strict=False, fractions=None):
    # Fig. 4.4. Intersect the ranges of shifts supported by all
    # photo-ID bars. No lengths or pulses enter the alignment.
    ticks = [l["x0"] for l in page.lines if l["top"] > 600 and l["width"] == 0]
    assert len(ticks) == 31

    def year(x):
        return 1990+30*(x-min(ticks))/(max(ticks)-min(ticks))

    origins = {}
    words = page.extract_words()
    for w, seq in histories.items():
        row, = [v["top"]+4.2 for v in words if v["text"] == w]

        def same_row(v):
            return abs((v["top"]+v["bottom"])/2-row) < 2

        photos = [(year(l["x0"]), year(l["x1"])) for l in page.lines
                  if same_row(l) and l["linewidth"] > 8]
        bar, = [s for s in page.curves if same_row(s) and s["width"] > 2]
        left, right = sorted(year(s["x0"]) for s in page.curves if same_row(s) and s["width"] < 1)
        span = seq[-1].t/100
        starts = [left, year(bar["x0"]), right-span, year(bar["x1"])-span]
        if (strict or w not in IDS) and max(starts)-min(starts) > .20:
            print("inconsistent dates", w, round(max(starts)-min(starts), 3))
            continue
        feasible = [(min(starts)-.10, max(starts)+.10)]
        for v in seq:
            intersections = [(max(lo, a-v.t/100-allowance), min(hi, b-v.t/100+allowance))
                             for lo, hi in feasible for a, b in photos]
            feasible = [(a, b) for a, b in intersections if a <= b]
        if feasible:
            lo, hi = min(a for a, b in feasible), max(b for a, b in feasible)
            if fractions is not None:
                point = lo+(hi-lo)*fractions.get(w, .5)
                assert any(a <= point <= b for a, b in feasible)
                lo = hi = point
            origins[w] = lo, hi
        else:
            print("no photo alignment", w)
    return origins


def windows(v, origins):
    lo, hi = origins[v.name]
    return lo+v.t/100, hi+v.t/100


def season(v, origins):
    return floor(sum(windows(v, origins))+.5)/2  # nearest Jan or July


def cases(histories, origins, library):
    # A shared shift cancels for a genuine pair. Across whales, keep
    # a candidate only when the date checks hold for all shifts.
    recent = {w: [v for v in histories[w] if windows(v, origins)[0] >= 2014] for w in origins}
    trials, empty, long = [], [], []
    for w, seq in recent.items():
        for own, query in zip(seq, seq[1:]):
            if query.t-own.t > 100:
                long.append(query.label())
                continue
            x, y = windows(own, origins)
            u, v = windows(query, origins)
            refs = [own]
            for other, visits in recent.items():
                if w == other:
                    continue
                choices = []
                for candidate in visits:
                    a, b = windows(candidate, origins)
                    if b >= u:
                        continue
                    if library:
                        if v-a <= 1:
                            choices.append((-candidate.t, candidate))
                    elif max(y-a, b-x) <= .5:
                        choices.append((abs(a+b-x-y), candidate))
                if choices:
                    refs.append(min(choices)[1])
            if len(refs) > 1:
                trials.append((query, refs))
            else:
                empty.append(query.label())
    print("post-2013 periods", sum(map(len, recent.values())), "over one year", long, "no rival", empty)
    return trials


def scores(query, refs, cut=LIMIT, e=0):
    # Put the genuine reference first only to count outcomes.
    distances = [abs(query.ipi-r.ipi) for r in refs]
    same = distances[0]-2*e <= cut
    diff = [d+2*e > cut for d in distances[1:]]
    proximity = [abs(refs[0].ipi-r.ipi) for r in refs[1:]]
    hard = [ok for ok, gap in zip(diff, proximity) if gap <= min(proximity)+4*e]
    if e:
        return same, fmean(diff), any(hard)
    nearest = (distances[0] == min(distances))/distances.count(min(distances))
    return same, fmean(diff), fmean(hard), same and all(diff), not all(diff), nearest, 1/len(refs)


def average(rows):
    return tuple(fmean(col) for col in zip(*rows))


def rates(trials, old=None):
    return average(scores(q, refs if old is None else [old[r.name] for r in refs])
                   for q, refs in trials)


def fmt(row):
    return " ".join(f"{x:.4f}" for x in row)


def check_limits(trials):
    k = ceil(.75*len(trials))
    gaps = sorted(abs(q.ipi-r[0].ipi) for q, r in trials)
    for e in (0, 10):
        minimum = max(0, gaps[k-1]-2*e)
        for cut in (LIMIT, minimum):
            best = average(scores(q, r, cut, e)[:3] for q, r in trials)
            print("read allowance", e, "cutoff", cut, "at least", k, "needed, rates", fmt(best))


def report(trials, origins, old, details=False):
    if not trials:
        print("no eligible comparisons")
        return
    people = defaultdict(list)
    dates = defaultdict(list)
    for q, refs in trials:
        people[q.name].append((q, refs))
        dates[season(q, origins)].append((q, refs))
        if details:
            print("query", q.label(), "year", season(q, origins), "elapsed years", (q.t-refs[0].t)/100,
                  "own then alternatives, signed gaps us",
                  *(f"{r.label()}={q.ipi-r.ipi}" for r in refs))
    print("queries", len(trials), "returners", len(people), "alternatives", sum(len(r)-1 for _, r in trials))
    reused = Counter(r for q, refs in trials for r in refs)
    print("distinct references, also queries, most uses, same season",
          len(reused), len(set(reused) & {q for q, _ in trials}), max(reused.values()),
          sum(season(q, origins) == season(r, origins) for q, refs in trials for r in refs))
    print("rates: same different hard unique wrong-if-removed nearest uniform")
    actual = rates(trials)
    print("recent", fmt(actual))
    print("older ", fmt(rates(trials, old)))
    print("by ID ", fmt(average(rates(rows) for rows in people.values())))
    print("by time", fmt(average(rates(rows) for rows in dates.values())))
    if len(people) < 4:
        print("below four IDs, coverage only")
        return
    for groups in (people, dates):
        for key, rows in groups.items():
            print("group", key, len(rows), fmt(rates(rows)))
    for group, keys, unit in (("ID", IDS, lambda v: v.name),
                              ("season", sorted({season(x, origins) for q, rr in trials for x in [q, *rr]}),
                               lambda v: season(v, origins))):
        omitted = []
        for key in keys:
            subset = [(q, [r for r in refs if unit(r) != key]) for q, refs in trials
                      if unit(q) != key and unit(refs[0]) != key]
            subset = [(q, refs) for q, refs in subset if len(refs) > 1]
            if subset:
                omitted.append((fmean(rates(subset)[:2]), key, len(subset)))
        print("omit", group, "balanced, omitted, remaining", min(omitted), max(omitted))
    # A single fixed preference among names, restricted to the actual roster each time.
    priority = [fmean(min(refs, key=lambda r: order.index(r.name)).name == q.name for q, refs in trials)
                for order in permutations(IDS)]
    print("fixed preference mean, best, at least as good as nearest",
          fmean(priority), max(priority), sum(p >= actual[5]-1e-12 for p in priority), "/", len(priority))
    check_limits(trials)


def distance(v, q):
    return abs(v.ipi-q.ipi)


def challenges(trials):
    close = defaultdict(list)
    margins = []
    for q, refs in trials:
        near = min(distance(r, refs[0]) for r in refs[1:]) <= LIMIT
        close[near].append((q, refs))
        margins.append(min(distance(q, r) for r in refs[1:])-distance(q, refs[0]))
    for near, rows in close.items():
        print("close competitor", near, len(rows), fmt(rates(rows)))
    # Two distances can each change by up to 20 us.
    print("nearest guaranteed, possible", sum(x > 40 for x in margins),
          sum(x >= -40 for x in margins))
    # A unique hit needs the own gap <= cutoff < every other gap.
    for e in (0, 20):
        spans = [(max(0, distance(q, refs[0])-e), min(distance(q, r) for r in refs[1:])+e)
                 for q, refs in trials]
        print("max unique, gap allowance", e,
              max(sum(lo <= cut < hi for lo, hi in spans) for cut, _ in spans))


def multiple_measurements(trials, marks):
    for variant in ("one query recording", "collapse equal marks"):
        decisions = []
        for q, refs in trials:
            if variant.startswith("one"):
                decisions.append(average(scores(q._replace(ipi=y), refs) for y in marks[q]))
            else:
                new, *others = [v._replace(ipi=fmean(set(marks[v]))) for v in [q, *refs]]
                decisions.append(scores(new, others))
        print(variant, fmt(average(decisions)))


def choose(query, refs):
    accepted = sorted((distance(r, query), r) for r in refs if distance(r, query) <= LIMIT)
    winner = None
    if accepted and (len(accepted) == 1 or accepted[0][0] < accepted[1][0]):
        winner = accepted[0][1].name
    return winner, winner if len(accepted) == 1 else None


def frontier(points, e, target):
    # Any false match no farther from its nearest name and no closer
    # to its runner-up must be accepted if we take a given hit. Conversely
    # the union of the accepted hits' upper sets realizes this bound.
    good, bad = [], []
    for own, rivals in points:
        gaps = sorted([own] + rivals + [float("inf")])
        if own < float("inf") and max(0, own-e) < min(rivals, default=float("inf"))+e:
            good.append((max(0, own-e), min(rivals, default=float("inf"))+e))
        elif gaps[0]+e < gaps[1]-e:
            bad.append((gaps[0]+e, gaps[1]-e))
    # e=20 lets each possible hit take its best distances independently
    # and each certain error its worst. A possible tie may abstain.
    states = {0: 0}  # bit mask of wrong names forced -> most hits selected
    for d1, d2 in good:
        blocked = sum(1 << i for i, (a, b) in enumerate(bad) if a <= d1 and b >= d2)
        for mask, n in list(states.items()):
            union = mask | blocked
            states[union] = max(states.get(union, 0), n+1)
    costs = [min((mask.bit_count() for mask, n in states.items() if n >= ceil(target*r)),
                 default=None) for r in (.5, .75)]
    return states[0], *costs


def pair_credit(query, own, others):
    d = abs(query-own)
    rivals = [abs(query-r) for r in others]
    slots = max(0, 2-sum(gap < d for gap in rivals))
    return min(1, slots/(1+rivals.count(d)))


def shortlists(tests, choices, old=None):
    # All visits first, then known returns with at least three names.
    rows, hits = [], 0
    for q, refs in tests:
        other = [r for r in refs if r.name != q.name]
        if len(other) == len(refs):
            continue
        own, = [r for r in refs if r.name == q.name]
        credit = pair_credit(q.ipi, own.ipi, [r.ipi for r in other])
        hits += credit
        if len(other) < 2:
            continue
        close = min(distance(own, r) for r in other) <= LIMIT
        safe = sorted(distance(q, r) for r in other)[1] > distance(q, own)+40
        draws = product(*(choices(q, r) for r in [q, own, *other]))
        single = fmean(pair_credit(a, b, c) for a, b, *c in draws)
        row = credit, 2/len(refs), safe, single
        if old:
            row += (pair_credit(q.ipi, old[q.name].ipi, [old[r.name].ipi for r in other]),)
        rows.append((q, {r.name for r in refs}, close, row))
        if credit < 1:
            print("pair miss", q.t, q.label(), credit)
    print("two nearest, all queries", hits, "/", len(tests))
    ids = sorted(set.union(*(names for _, names, _, _ in rows)))

    def summarize(items, equal_groups):
        if not equal_groups:
            return average(v for q, v in items)
        groups = defaultdict(list)
        for q, v in items:
            groups[(0 if old else q.t), q.name].append(v)
        years = defaultdict(list)
        for (yr, w), group in groups.items():
            years[yr].append(average(group))
        return average(average(values) for values in years.values())

    print("pairs: nearest, random, guaranteed, single" + (", older" if old else ""))
    for close in (True, False):
        values = [v for _, _, near, v in rows if near == close]
        print("near rival", close, len(values), fmt(average(values)))
    for equal_groups in (False, True):
        best = max(summarize([(q, (sum(order.index(w) < order.index(q.name) for w in names) < 2,))
                              for q, names, _, _ in rows], equal_groups)[0] for order in permutations(ids))
        value = summarize([(q, v) for q, _, _, v in rows], equal_groups)
        print("pair equal groups", equal_groups, len(rows), fmt(value), "best order", best)


def confidence(tests, details=False, mixed=False):
    full, masked, keys = [], [], []
    for q, refs in tests:
        if not refs:
            continue
        own = next((distance(q, r) for r in refs if r.name == q.name), float("inf"))
        rivals = [distance(q, r) for r in refs if r.name != q.name]
        full.append((own, rivals))
        keys.append((q.t, q.label()))
        if own != float("inf") and rivals:
            masked.append((float("inf"), rivals))
    if details:
        hits = [(d, min(r, default=float("inf"))) for d, r in full if d < min(r, default=float("inf"))]
        for key, (d, r) in zip(keys, full):
            for hide in (False, True):
                if hide and d == float("inf"):
                    continue
                a, b = sorted([float("inf") if hide else d, *r, float("inf")])[:2]
                if a < b and (hide or a < d):
                    forced = sum(a <= x and b >= y for x, y in hits)
                    if forced:
                        print("false name", *key, "masked", hide, a, b, "blocks", forced, "/", len(hits))
    sizes = (1,) if mixed else (1, 2)
    for min_size in sizes:
        for hide in (False, True):
            cases = [(d, r) for d, r in full+(masked if hide else [])
                     if len(r)+int(d < float("inf")) >= min_size]
            returns = sum(d < float("inf") for d, _ in cases)
            print("min candidates", min_size, "add masked", hide, "returns", returns,
                  "nonempty", len(cases))
            counts = [[0, 0] for _ in range(3)]
            for own, rivals in cases:
                a, b = sorted([own, *rivals, float("inf")])[:2]
                for k, take in enumerate([a <= LIMIT, a <= LIMIT < b, 2*a <= b]):
                    if take and a < b:
                        counts[k][int(own != a)] += 1
            print("correct and wrong, nearest within cutoff, unique, twofold", counts)
            for e in (0, 20):
                print("allowance", e, "safe hits, errors needed at half and 75%",
                      *frontier(cases, e, returns))


def latest(q, visits, origins, blind=False):
    u, v = windows(q, origins)
    previous = {}
    for r in visits:
        a, b = windows(r, origins)
        eligible = b < u and v-a <= 1
        if not blind and q.name == r.name:
            eligible = 0 < q.t-r.t <= 100
        if eligible:
            previous[r.name] = r  # ascending time per name
    return list(previous.values())


def possible_rivals(trials, histories, origins, details):
    # Deliberately include the most confusing mark from any possibly
    # eligible period per rival. Their dates need not be jointly feasible.
    visits = [v for w in origins for v in histories[w] if windows(v, origins)[0] >= 2014]
    margins = {}
    for q, refs in trials:
        if len(refs) < 3:
            continue
        u, v = windows(q, origins)
        best = {}
        for r in visits:
            a, b = windows(r, origins)
            if r.name != q.name and a < v and u-b <= 1:
                best[r.name] = min(distance(q, r), best.get(r.name, float("inf")))
        margins[q.label()] = sorted(best.values())[1]-distance(q, refs[0])
    print("possible rivals, IDs", len(origins), "guaranteed two", sum(m > 0 for m in margins.values()),
          "with reading error", sum(m > 40 for m in margins.values()), "/", len(margins))
    if details:
        print("small margins", {key: m for key, m in margins.items() if m <= 40})


def one_calendar(page, histories, trials, details):
    # A certificate found in hindsight. Check the photo intersections
    # again, since an interior point of their hull might lie in a gap.
    fractions = {"HL250": .625, "HL140": .625, "LNL160": .125, "MLN230": .8, "NN70": .8}
    dates = calendar(page, histories, .10, fractions=fractions)
    visits = [v for w in dates for v in histories[w] if windows(v, dates)[0] >= 2014]
    missed = []
    total = 0
    for q, refs in trials:
        if len(refs) < 3:
            continue
        total += 1
        roster = latest(q, visits, dates)
        assert refs[0] in roster
        better = sorted((distance(q, r), r) for r in roster if distance(q, r) < distance(q, refs[0]))
        if len(better) >= 2:
            missed.append(q.label())
            ages = [windows(q, dates)[0]-windows(r, dates)[0] for _, r in better[:2]]
            assert all(.01 <= age <= .99 for age in ages)
            if details:
                print("calendar miss", q.label(), "own", distance(q, refs[0]), "closer",
                      *(f"{r.label()}={gap}" for gap, r in better[:2]), "ages", fmt(ages))
    print("one calendar, off list", len(missed), "/", total, missed)


def outsiders(histories, extra, origins, details, blind):
    main = [v for w in histories if w in origins for v in histories[w] if windows(v, origins)[0] >= 2014]
    more = [v for w in extra if w in origins for v in extra[w] if windows(v, origins)[0] >= 2014]
    # One query per extra ID. Each is absent from the original library.
    first = {v.name: v for v in reversed(more)}
    probes = [(q, latest(q, main, origins)) for q in first.values()]
    if not blind:
        wrong = Counter()
        for q, refs in probes:
            a, b = choose(q, refs)
            wrong[bool(refs), a is not None, b is not None] += 1
            if details:
                print("outsider", q.label(), "nearest and unique", a, b,
                      *(f"{r.label()}={q.ipi-r.ipi}" for r in refs))
        print("extra endpoints", len(more), "new IDs", len(first), "nonempty, nearest error, unique error", wrong)

    counts, pairs, sizes = Counter(), [], []
    for q in main:
        old = latest(q, main, origins, blind)
        probes.append((q, old))
        new = latest(q, more, origins)
        before, after = choose(q, old), choose(q, old+new)
        own = next((r for r in old if r.name == q.name), None)
        counts[bool(own), *outcomes(q, after)] += 1
        sizes.append((len(old), len(old+new)))
        if own and len(old) >= 3:
            pairs.append(tuple(pair_credit(q.ipi, own.ipi, [r.ipi for r in refs if r != own])
                               for refs in (old, old+new)))
        if details and new:
            print("enlarged", q.label(), "sizes", *sizes[-1], "nearest and unique", before, after,
                  *(f"{r.label()}={q.ipi-r.ipi}" for r in new))
    print("enlarged blind", blind, "total sizes", *map(sum, zip(*sizes)),
          "top two", *map(sum, zip(*pairs)), "/", len(pairs))
    print("enlarged present, nearest, unique", counts)
    print("original library including outsider queries, blind", blind)
    confidence(probes, details, mixed=True)


def outcomes(q, names):
    return tuple("skip" if w is None else "ok" if w == q.name else "error" for w in names)


def open_test(histories, origins, trials, details, marks, old, blind=False):
    # Independent of the query pulse. Use dates only. Observations from
    # the same ID share the time origin, so compare elapsed times directly.
    visits = [v for w in origins for v in histories[w] if windows(v, origins)[0] >= 2014]
    counts = Counter()
    tests = []
    audited = {}
    most_recent = []
    blind_scores, missing = [], []
    for q in visits:
        refs = latest(q, visits, origins, blind)
        names = [r.name for r in refs]
        present = q.name in names
        if blind and not present and any(r.name == q.name and 0 < q.t-r.t <= 100 for r in visits):
            missing.append(q.label())
        tests.append((q, refs))
        winners = choose(q, refs)
        counts[present, min(2, len(refs)), *outcomes(q, winners)] += 1
        if details:
            print("open", q.label(), "present", present, "nearest and unique", *winners,
                  *(f"{r.label()}={q.ipi-r.ipi}" for r in refs))
        if present and len(refs) > 1:
            blind_scores.append((q, sorted(refs, key=lambda r: r.name != q.name)))
            audited[q] = set(refs)
            dates = [sum(windows(r, origins)) for r in refs]
            most_recent.append((dates[names.index(q.name)] == max(dates))/dates.count(max(dates)))
    if blind:
        print("independent date errors, lost", missing, "retained multi", len(blind_scores), fmt(rates(blind_scores)))
    else:
        assert audited == {q: set(refs) for q, refs in trials}
    print("most recent name credit", sum(most_recent), "/", len(most_recent))
    for keys, n in sorted(counts.items()):
        print("present, candidates (2=2+), nearest, unique, count", *keys, n)
    confidence(tests, details and not blind)
    shortlists(tests, lambda q, r: marks[r], old)


def recordings(folder):
    # Bøttcher et al., Fig. 4. Each filled disk denotes one recording.
    path = folder/"bottcher2018.pdf"
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != (
                "c739f64d1f1c908c90166eb569dc09192ec901ec35cdbe89acab3332e67c808b"):
            raise ValueError("Unexpected edition of Bøttcher et al. (2018)")
    years = defaultdict(dict)
    with pdfplumber.open(path, pages=[4, 7]) as pdf:
        counts, page = pdf.pages
        total = {line[1]: int(line.split()[1]) for line in counts.extract_text().splitlines()
                 if line.startswith("#") and line[1].isdigit()}
        frame, copy = [r for r in page.rects if r["top"] > 550 and r["width"] > 285 and r["height"] > 168]
        assert all(frame[k] == copy[k] for k in ("top", "bottom", "x0", "x1"))
        legend = sorted((r["top"], r["non_stroking_color"]) for r in page.rects
                        if 79 < r["x0"] < 80 and 670 < r["top"] < 720)
        for w, (_, color) in zip("234679", legend, strict=True):
            dots = [s for s in page.curves if s["non_stroking_color"] == color and len(s["pts"]) == 11
                    and frame["top"] < s["top"] < frame["bottom"] and abs(s["width"]-3.61) < .01]
            assert len(dots) == total[w]
            for dot in dots:
                x = (dot["x0"]+dot["x1"])/2
                y = (dot["top"]+dot["bottom"])/2
                date = 2004+12*(x-frame["x0"])/frame["width"]
                yr = round(date)
                assert abs(yr-date) < .02
                us = round(2000+1500*(frame["bottom"]-y)/frame["height"])
                group = years[yr].setdefault(w, [])
                group.append(Visit(w, len(group)+1, yr, us))
    print("towed Table I", total, "plotted", sum(len(g) for groups in years.values() for g in groups.values()))
    return years


def single_reference(groups):
    # All draws of one recording for each candidate. One vote per
    # returning ID, averaged over queries and draws. Permute ID blocks
    # once per year, consistently over every draw in that year.
    matrix = Counter()
    results = []
    queries = [w for w in groups if len(groups[w]) > 1]
    for sample in product(*groups.values()):
        credit = []
        for w in queries:
            refs = sorted(sample, key=lambda r: r.name != w)
            qs = [q for q in groups[w] if q != refs[0]]
            credit.append(average(scores(q, refs) for q in qs))
            for q in qs:
                gaps = [distance(q, r) for r in refs]
                for r, gap in zip(refs, gaps):
                    if gap == min(gaps):
                        matrix[w, r.name] += 1/(len(qs)*gaps.count(gap))
        results.append(average(credit))
    null = [fmean(matrix[w, dest] for w, dest in zip(groups, order) if w in queries)/len(results)
            for order in permutations(groups)]
    assert abs(null[0]-average(results)[5]) < 1e-10
    print("one per ID", len(results), "draws", fmt(average(results)))
    return average(results), null


def towed(folder, details):
    trials, nulls, draws, rosters = [], [], [], []
    tests = []
    for yr, groups in sorted(recordings(folder).items()):
        print("year", yr, "counts", {w: len(v) for w, v in groups.items()})
        if len(groups) < 2:
            continue
        for w, recordings_w in groups.items():
            for q in recordings_w:
                refs = {}
                for name, recordings_i in groups.items():
                    values = [r.ipi for r in recordings_i if r != q]
                    if values:
                        refs[name] = Visit(name, 0, yr, round(fmean(values)))
                tests.append((q, list(refs.values())))
                if w not in refs:
                    print("absent", q.label(), "nearest and unique", *choose(q, refs.values()))
                    continue
                choices = [refs.pop(w), *refs.values()]
                trials.append((q, choices))
                if details:
                    print("towed", yr, q.label(), "own then alternatives, signed gaps us",
                          *(f"{r.name}={q.ipi-r.ipi}" for r in choices))
        rosters.append(groups)
        result, null = single_reference(groups)
        draws.append(result)
        nulls.append(null)

    def summarize(rows):
        both = defaultdict(list)
        for q, refs in rows:
            both[q.t, q.name].append((q, refs))
        years = defaultdict(list)
        for (yr, w), subset in both.items():
            years[yr].append(rates(subset))
        return average([average(a) for a in years.values()]), average([rates(a) for a in both.values()])

    ids = sorted({q.name for q, _ in trials})
    years = sorted({q.t for q, _ in trials})
    assert len(ids) >= 4 and len(years) >= 3
    print("towed pooled", len(trials), fmt(rates(trials)))
    print("equal years then IDs", fmt(summarize(trials)[0]), "equal ID-year", fmt(summarize(trials)[1]))
    challenges(trials)
    for yr in years:
        rows = [(q, r) for q, r in trials if q.t == yr]
        print("year rates", yr, len(rows), fmt(summarize(rows)[0]))
        print("omit year", yr, fmt(summarize([(q, r) for q, r in trials if q.t != yr])[0]))
    for w in ids:
        rows = [(q, [r for r in refs if r.name != w]) for q, refs in trials if q.name != w]
        print("omit ID", w, fmt(summarize(rows)[0]))
    observed = average(draws)
    tail, total = 0, 0
    for draw in product(*nulls):
        total += 1
        tail += fmean(draw) >= observed[5]-1e-10
    print("single equal years", fmt(observed), "whole-name tail", tail, "/", total)
    best = max(fmean(fmean(order.index(w) == min(map(order.index, group)) for w in group if len(group[w]) > 1)
                     for group in rosters) for order in permutations(ids))
    print("best fixed preference", best)
    confidence(tests, details)

    def choices(q, r):
        if q == r:
            return [q.ipi]
        return [v.ipi for v in by_year[q.t][r.name] if v != q]

    by_year = dict(zip(years, rosters, strict=True))
    shortlists(tests, choices)


def main(folder, details):
    path = folder/"dickson2020.pdf"
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected edition of Dickson (2020)")
    with pdfplumber.open(path, pages=[58, 59, 61, 63]) as pdf:
        *tables, graph, timeline = pdf.pages
        histories, marks, endpoints = read_panels(graph, tables)
        for allowance in (.10, .05, .20):
            origins = calendar(timeline, histories, allowance)
            old = {w: max((v for v in histories[w] if windows(v, origins)[1] < 2014),
                          key=lambda v: v.t) for w in origins}
            print("photo allowance", allowance, "origins", {w: fmt(o) for w, o in origins.items()})
            for library in (False, True):
                print("recent library" if library else "time matched")
                trials = cases(histories, origins, library)
                report(trials, origins, old, details)
                if allowance == .10:
                    challenges(trials)
                    multiple_measurements(trials, marks)
                    reduced = {w: o for w, o in origins.items() if w not in ("HL160", "HL250")}
                    subset = cases(histories, reduced, library)
                    print("omit discrepant IDs, coverage only", len(subset), fmt(rates(subset)))
                    if library:
                        original_library = trials
                        for blind in (False, True):
                            open_test(histories, origins, trials, details, marks, old, blind)
            all_dates = origins | calendar(timeline, endpoints, allowance)
            for blind in (False, True):
                outsiders(histories, endpoints, all_dates, details and not blind, blind)
            if allowance == .10:
                series = {w: seq for w, seq in (histories | endpoints).items() if w in all_dates}
                for dates in (origins, all_dates):
                    possible_rivals(original_library, series, dates, details)
                one_calendar(timeline, series, original_library, details)
                print("strict date agreement, coverage audit")
                strict_dates = calendar(timeline, histories, allowance, strict=True)
                strict_pairs = cases(histories, strict_dates, False)
                print("strict pairs, returners", len(strict_pairs), len({q.name for q, _ in strict_pairs}))
                expanded = {w: o for w, o in all_dates.items() if w in strict_dates or w in endpoints}
                outsiders(histories, endpoints, expanded, False, False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--towed", action="store_true", help="also check Dominica within each field year")
    args = parser.parse_args()
    main(args.root, args.details)
    if args.towed:
        towed(args.root, args.details)
