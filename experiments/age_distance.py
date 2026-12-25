"""T-320. One encounter. Times relative to delivery, distances in newborn lengths."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import pymupdf

PAPER = "8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0"
HAIFA = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
NAMES = ("Rounder", "Aurora", "Ariel", "Atwood", "Snow", "Soursop",
         "Accra", "YoY", "Fruit", "Allan", "Lady")
YOUNG = ("Aurora", "Ariel", "Accra", "YoY")
OLDER = ("Rounder", "Atwood", "Snow", "Soursop", "Fruit", "Lady")
# Fig 4E first marker x (pt), corresponding seconds in S8D, inclusive grid.
PANELS = ((94.232, 1416.363, 1420, 2060), (248.654, 10473.915, 10480, 10630))
START = {282: 1185, 283: 1618, 292: 9800}  # T-237 nominal readings
NS = 10**9


def tracks(pdf):
    """One filled ellipse per mark. Ignore outlines and simplified connectors."""
    with pymupdf.open(pdf) as doc:
        ink = doc[15].get_drawings()
    # Each trace follows two tick pairs for distances 0 and 10.
    lines = sorted((round(ink[i-4]["rect"].y0, 3), p["color"])
                   for i, p in enumerate(ink) if len(p["items"]) > 80
                   and 90 < p["rect"].x0 < 200 and 265 < p["rect"].y0 < 420)
    key = {color: (name, zero) for name, (zero, color) in zip(NAMES, lines, strict=True)}
    dots = defaultdict(list)
    for p in ink:
        r = p["rect"]
        if p["fill"] not in key or len(p["items"]) != 8 or abs(r.width - 1.812) > .003:
            continue
        name, zero = key[p["fill"]]
        x, y = (round((a + b) * 1000) / 2000 for a, b in ((r.x0, r.x1), (r.y0, r.y1)))
        x0, t0, _, _ = PANELS[int(x > 230)]
        dots[name].append((t0 + (x - x0) / .18007, max(0, zero - y) / .6429))
    counts = [len(dots[w]) for w in NAMES]
    if counts != [479, 409, 430, 436, 434, 444, 472, 299, 267, 289, 270]:
        raise ValueError(f"Unexpected Fig 4E marks {counts}")
    print("Fig 4E", dict(zip(NAMES, counts)))
    return {w: sorted(dots[w]) for w in YOUNG + OLDER}


class Cue(NamedTuple):
    fifth: int
    row: int
    span: int
    competing: bool

    def reduction(self):
        return .25 * min(1, max(0, (NS - self.span) / (NS / 2)))


def collision(clicks, x, i):
    """Another series has a mark within 2 ms of x on the same hydrophone."""
    j = bisect_left(clicks, (x - 2_000_000,))
    while j < len(clicks) and clicks[j][0] <= x + 2_000_000:
        if clicks[j][1] != i:
            return True
        j += 1
    return False


def recordings(path):
    rows = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            k = int(r["Recording"].split("-")[1])
            if k in START:
                start = round(NS * Decimal(r["TfS"]))
                gaps = [round(NS * Decimal(r[f"ICI{j}"])) for j in range(1, 40)]
                if any(g <= 0 for g in gaps[:sum(g > 0 for g in gaps)]):
                    raise ValueError(f"Internal gap at row {i}")
                rows[k][i] = list(accumulate((g for g in gaps if g > 0), initial=start))
    rec = {}
    for k, data in rows.items():
        clicks = sorted((x, i) for i, xs in data.items() for x in xs)

        starts = [xs[0] for xs in data.values()]
        cues = sorted(Cue(xs[4], i, xs[4] - xs[0], any(collision(clicks, x, i) for x in xs[:5]))
                      for i, xs in data.items() if len(xs) >= 5)
        rec[k] = min(starts), max(starts), cues
        print(k, "rows, clicks, eligible, competing", len(data), len(clicks),
              len(cues), sum(c.competing for c in cues))
    return rec


def nearest(dots, t):
    j = bisect_left(dots, (t,))
    mark = min(dots[max(0, j-1):j+1], key=lambda p: abs(p[0] - t))
    return mark if abs(mark[0] - t) <= 1 else None


class Motion(NamedTuple):
    name: str
    times: tuple
    early: float
    last: float
    actual: float

    def project(self, subtract=0):
        return max(0, self.last + .5 * (self.last - self.early) - subtract)


def grid(dots, phase=0, verbose=False):
    """Condition on visible follow-up. Forecasts themselves only use the past."""
    out, losses, whales = {}, Counter(), Counter()
    for _, _, first, last in PANELS:
        for t in range(first + phase, last + phase + 1, 10):
            counts, seen = Counter(), []
            for w, series in dots.items():
                points = [nearest(series, t + dt) for dt in (-13, -3, 10)]
                if None in points[:2]:
                    whales["history"] += 1
                    continue
                counts[w in YOUNG] += 1
                if points[2] is None:
                    whales["future"] += 1
                    continue
                times, values = zip(*points)
                seen.append(Motion(w, times, *values))
                whales["complete"] += 1
            young = [w for w in seen if w.name in YOUNG]
            old = [w for w in seen if w.name in OLDER]
            if min(counts[True], counts[False]) < 2:
                losses["history"] += 1
            elif min(len(young), len(old)) < 2:
                losses["future"] += 1
            else:
                out[t] = list(product(young, old))
    if verbose:
        print("whale-times", dict(whales), "grid exclusions", dict(losses), "pass", len(out))
    return out


def errors(y, a, q):
    """Absolute errors in young minus older distance. Only the score uses actual."""
    observed = y.actual - a.actual
    predictions = (y.last - a.last, y.project() - a.project(),
                   y.project(q) - a.project(), y.project(.25) - a.project(),
                   y.project(q) - a.project(q))
    return tuple(abs(x - observed) for x in predictions)


class Case(NamedTuple):
    time: int
    file: int
    cue: Cue
    pairs: list

    def scores(self, amount=None):
        q = self.cue.reduction() if amount is None else amount
        return tuple(map(fmean, zip(*(errors(y, a, q) for y, a in self.pairs))))

    def bounds(self):
        # One possible caller per mark. Removing it removes ALL its pairs.
        terms = {}
        for y, a in self.pairs:
            _, base, new, *_ = errors(y, a, self.cue.reduction())
            terms[y.name, a.name] = base - new
        options = {w: fmean(v for names, v in terms.items() if w not in names)
                   for w in YOUNG + OLDER + ("outside",)}
        return min(options.values()), max(options.values())


def join(video, rec, lead=65, verbose=False, shift_ns=0):
    cases, audit = [], Counter()
    for t, pairs in video.items():
        choices = []
        for k, (start, end, cues) in rec.items():
            right = (t - lead - START[k]) * NS - shift_ns
            if start <= right - 10*NS and right <= end:
                choices.append((k, cues, right))
        if len(choices) != 1:
            audit["ambiguous" if choices else "outside"] += 1
            continue
        k, cues, right = choices[0]
        j = bisect_right(cues, right, key=lambda c: c.fifth)
        if not j or cues[j-1].fifth <= right - 10*NS:
            audit["no fifth"] += 1
            continue
        cases.append(Case(t, k, cues[j-1], pairs))
    if verbose:
        print("lead", lead, "audio exclusions", dict(audit))
    return cases


def subset(cases, keep):
    for c in cases:
        pairs = [(y, a) for y, a in c.pairs if keep(y, a)]
        if pairs:
            yield c._replace(pairs=pairs)


def gain(cases):
    return fmean(base - new for _, base, new, *_ in (c.scores() for c in cases))


def show(label, cases):
    cases = list(cases)
    if not cases:
        print(label, 0)
        return
    results = [c.scores() for c in cases]
    improved = sum(b - n > 1e-10 for _, b, n, *_ in results)
    worse = sum(n - b > 1e-10 for _, b, n, *_ in results)
    changed = sum(any(y.project() != y.project(c.cue.reduction()) for y, _ in c.pairs)
                  for c in cases)
    print(label, len(cases), sum(len(c.pairs) for c in cases), changed, improved, worse,
          *(f"{fmean(col):.6f}" for col in zip(*results)), f"{gain(cases):+.6f}")


def rotations(cases):
    by_file = defaultdict(list)
    for c in cases:
        by_file[c.file].append(c)
    totals = []
    for group in by_file.values():
        weights = [c.cue.reduction() for c in group]
        totals.append([sum(c.scores(q)[2] for c, q in zip(group, weights[j:] + weights[:j]))
                       for j in range(len(group))])
    original = sum(row[0] for row in totals)
    values = [sum(parts) for parts in product(*totals)]
    print("rotations <= observed", sum(x <= original + 1e-10 for x in values), "/", len(values))


def ceiling(cases):
    # Each loss is piecewise linear until the young projection hits zero.
    # Between consecutive knots a minimizing block can slide to an endpoint.
    knots = {0, .25}
    groups = defaultdict(list)
    hold_cue = []
    for c in cases:
        groups[c.cue.span].append(c)
        hold_cue.append(fmean(abs(max(0, y.last - c.cue.reduction()) - a.last
                                   - (y.actual - a.actual)) for y, a in c.pairs))
        for y, a in c.pairs:
            zero_error = y.project() - a.project() - (y.actual - a.actual)
            knots.update(x for x in (zero_error, y.project()) if 0 < x < .25)
    levels = sorted(knots)
    best, free = [0.] * len(levels), 0.
    # Longest span first. At a shorter span allow any previous level <= this one.
    for span in sorted(groups, reverse=True):
        costs = [0.] * len(levels)
        for c in groups[span]:
            loss = [c.scores(q)[2] for q in levels]
            free += min(loss)
            costs = [x + y for x, y in zip(costs, loss)]
        best = [prior + cost for prior, cost in zip(accumulate(best, min), costs)]
    print("hold + cue, monotone fit, free fit", round(fmean(hold_cue), 6),
          round(min(best)/len(cases), 6), round(free/len(cases), 6))


def report(cases, details):
    print("sample times pairs changed wins losses hold project cue constant both saved")
    show("all", cases)
    print("distinct calls, whale-times, dyads, spans <.5 and >=1",
          len({c.cue.row for c in cases}),
          len({(c.time, w.name) for c in cases for pair in c.pairs for w in pair}),
          len({(y.name, a.name) for c in cases for y, a in c.pairs}),
          sum(c.cue.span < NS / 2 for c in cases), sum(c.cue.span >= NS for c in cases))
    for k in START:
        show(k, (c for c in cases if c.file == k))
    show("clean", (c for c in cases if not c.cue.competing))
    show("same frames", subset(cases, lambda y, a:
         all(abs(t - s) < .02 for t, s in zip(y.times, a.times))))
    for closing in (True, False):
        show(f"closing={closing}", subset(cases, lambda y, a, flag=closing:
             (y.last - a.last < y.early - a.early - 1e-10) == flag))
    show("omit minute 24", (c for c in cases if c.time // 60 != 24))
    for w in YOUNG + OLDER:
        show("omit " + w, subset(cases, lambda y, a, name=w: name not in (y.name, a.name)))
    minutes = sorted({c.time // 60 for c in cases})
    deleted = {m: round(gain(c for c in cases if c.time // 60 != m), 6)
               for m in minutes} if len(minutes) > 1 else {}
    print("omit minute", deleted)
    limits = [c.bounds() for c in cases]
    print("caller envelope", *(round(fmean(x), 6) for x in zip(*limits)),
          "always helps", sum(lo > 1e-10 for lo, hi in limits),
          "always hurts", sum(hi < -1e-10 for lo, hi in limits))
    rotations(cases)
    ceiling(cases)
    show("no floor", subset(cases, lambda y, a: min(y.project(), a.project()) >= .25))
    if details:
        print("t file row span competing pairs saved lower upper")
        for c in cases:
            print(c.time, c.file, c.cue.row, c.cue.span / NS, c.cue.competing,
                  len(c.pairs), *(f"{v:.7f}" for v in (gain([c]), *c.bounds())))
            for y, a in c.pairs:
                print("pair", c.time, y.name, a.name, *(f"{x:.7f}" for x in
                      (y.actual - a.actual, y.project() - a.project(),
                       y.project(c.cue.reduction()) - a.project(),
                       *errors(y, a, c.cue.reduction()))))


def pre_call(cases, dots, video, rec):
    # Keep complete earlier comparisons, including explicitly unchanged histories.
    by_direction = {True: [], False: []}
    unavailable = 0
    for c in cases:
        earliest = START[c.file] + (c.cue.fifth - c.cue.span) / NS - 60
        groups = defaultdict(list)
        for y, a in c.pairs:
            marks = [nearest(dots[w.name], c.time - lag)
                     for w in (y, a) for lag in (153, 143)]
            if None in marks or max(p[0] for p in marks) >= earliest:
                unavailable += 1
                continue
            y0, y1, a0, a1 = [p[1] for p in marks]
            groups[y1 - a1 < y0 - a0 - 1e-10].append((y, a))
        for closing, pairs in groups.items():
            by_direction[closing].append(c._replace(pairs=pairs))
    for closing, out in by_direction.items():
        show(f"before cue closing={closing}", out)
    print("unavailable before cue", unavailable)
    example = [c for s in range(-60, 61) for c in join({1570: video[1570]}, rec, 65 + s)]
    print("1570 s across clocks, positive / eligible / tried",
          sum(c.cue.reduction() > 0 for c in example), len(example), 121)


def continuous_clock(video, rec, lead):
    # With origins moved later by s, the right edge in file time is r - s.
    # Membership can change only at a file edge or a fifth click.
    cuts = {-60*NS, 60*NS}
    for k, (start, end, cues) in rec.items():
        edges = {start + 10*NS, end}
        edges.update(c.fifth + d for c in cues for d in (0, 10*NS))
        for t in video:
            r = (t - lead - START[k]) * NS
            cuts.update(r - x for x in edges if abs(r - x) <= 60*NS)
    # Nanosecond endpoints and half-nanosecond midpoints are exact here.
    probes = [(s, 0) for s in cuts]
    probes.extend(((l + r) / 2, r - l) for l, r in pairwise(sorted(cuts)))
    counts, saved, cache = [], [], {}
    hits, duration = Counter(), Counter()
    passing_edges = []
    for s, width in probes:
        cases = join(video, rec, lead, shift_ns=s)
        counts.append(len(cases))
        scores = []
        for c in cases:
            key = c.time, c.cue.row
            if key not in cache:
                cache[key] = c.scores()[:3]
            scores.append(cache[key])
        hold, base, cue = map(fmean, zip(*scores))
        saved.append(base - cue)
        passes = base - cue >= .02 and cue < hold
        flags = {"target": base - cue >= .02, "also beats hold": passes}
        if passes:
            passing_edges.extend((s - width/2, s + width/2))
        if lead == 65:
            flags["1570 eligible"] = any(c.time == 1570 for c in cases)
            flags["1570 positive"] = any(c.time == 1570 and c.cue.reduction() > 0 for c in cases)
        for key, ok in flags.items():
            hits[key] += int(ok)
            duration[key] += width * ok
    print("continuous probes", len(probes), "times", min(counts), max(counts),
          "saved", round(min(saved), 6), round(max(saved), 6))
    for key in hits:
        print(key, "probes", hits[key], "seconds", duration[key] / NS)
    if passing_edges:
        print("outer bounds of joint passes (s)", min(passing_edges)/NS, max(passing_edges)/NS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    for path, expected in ((args.pdf, PAPER), (args.csv, HAIFA)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected input {path.name}")
    dots, rec = tracks(args.pdf), recordings(args.csv)
    video = grid(dots, verbose=True)
    for lead in (65, 5):
        cases = join(video, rec, lead, True)
        if cases:
            report(cases, args.details)
            if lead == 65:
                pre_call(cases, dots, video, rec)
        for label, versions in [
            ("clock", (join(video, rec, lead + s) for s in range(-60, 61))),
            ("phase", (join(grid(dots, i), rec, lead) for i in range(10))),
        ]:
            gains = [gain(v) for v in versions if v]
            print(label, "positive", sum(g > 0 for g in gains), "/", len(gains),
                  "range", round(min(gains), 6), round(max(gains), 6))
        continuous_clock(video, rec, lead)


if __name__ == "__main__":
    main()
