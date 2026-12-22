"""Localize worksheet marks in a second recording after three calibration pairs."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import product
from math import inf
from pathlib import Path
from statistics import median

import soundfile as sf
import xlrd

HZ, MS = 60000, 60
PAIRS = {("a15", "b19"): 9, ("a16", "b21"): 13}


@dataclass(frozen=True)
class Call:
    file: str
    row: int
    credit: int
    times: tuple

    @property
    def start(self):
        return self.times[0]


def inputs(root):
    files, queries, calls = {}, defaultdict(list), []
    pins = Path(__file__).with_name("sensor-shape.sha256")
    for line in pins.read_text().splitlines():
        digest, name = line.split()
        path = root / name
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)
        key = name[5] + path.stem.split("_")[-1]
        if path.suffix == ".flac":
            files[key] = path
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            if isinstance(r[4], (int, float)):
                queries[key].append((round(r[4]*HZ), i+1))
            t = tuple(round(x*HZ) for x in r[4:] if x != "")
            if len(t) == r[0] and r[1] in (0, 1) and all(x < y for x, y in zip(t, t[1:])):
                calls.append(Call(key, i+1, int(r[1]), t))
        print("sheet", key, sheet.nrows-1, "numeric first", len(queries[key]))
    if sum(map(len, queries.values())) != len(calls):
        raise ValueError('Check worksheet coverage for the post hoc audit')
    return files, queries, calls


def references(calls):
    """Rebuild #202. Supply only the first three links per pair to calibration."""
    links = defaultdict(list)
    degree = Counter()
    for a, b in product([x for x in calls if x.file[0] == "a"],
                        [x for x in calls if x.file[0] == "b"]):
        if len(a.times) < 4 or len(a.times) != len(b.times):
            continue
        delta = [v-u for u, v in zip(a.times, b.times)]
        if max(abs(y-x) for x, y in zip(delta, delta[1:])) <= 120:
            links[a.file, b.file].append((a, b))
            degree.update([a, b])
    kept = {}
    for pair, hits in links.items():
        unique = [(a, b) for a, b in hits if degree[a] == degree[b] == 1]
        if len(unique) < 4:
            continue
        lag = [b.start-a.start for a, b in unique]
        good = [edge for i, edge in enumerate(unique)
                if abs(lag[i]-median(lag[:i]+lag[i+1:])) <= 900]
        if good:
            kept[pair] = sorted(good, key=lambda x: (x[0].start, x[0].row))
    if {k: len(v) for k, v in kept.items()} != PAIRS:
        raise ValueError("Expected the 9 and 13 reference links from #202")
    return kept


def peak(audio, center, width, floor):
    lo, hi = center-width, center+width
    if lo <= floor or hi >= len(audio):
        return None
    audio.seek(lo)
    # Convert to Python integers before abs, including the negative 16-bit rail.
    block = audio.read(hi-lo+1, dtype="int16").tolist()
    index = max(range(len(block)), key=lambda i: abs(block[i]))
    return lo+index, abs(block[index]), min(block) == -32768 or max(block) == 32767


def issue(audio, queries, warm):
    if (audio.channels, audio.samplerate, audio.subtype) != (1, HZ, "PCM_16"):
        raise ValueError(audio.name)
    cut = max(a.times[-1] for a, b in warm) + 100*MS
    floor = max(b.times[-1] for a, b in warm) + 100*MS
    offsets = [b.start-a.start for a, b in warm]
    print("calibration", [(a.row, b.row) for a, b in warm], offsets, "cutoffs", cut, floor)
    out = []
    for t, row in sorted(queries):
        if t <= cut:
            continue
        center = t + median(offsets)
        main = peak(audio, center, 10*MS, floor)
        out.append((row, center, t+offsets[-1], main))
    return floor, out


def evaluate(audio, queries, links, details):
    floor, issued = issue(audio, queries, links[:3])
    truth = {a.row: (a, b) for a, b in links[3:]}
    results = []
    ends, last_kept, overlaps, unknown, outside = -1, -1, 0, 0, 0
    for row, center, latest, main in issued:
        if not main:
            outside += 1
        if row not in truth:
            unknown += 1
            if details:
                print("unverified", row, center, main)
            continue
        a, b = truth[row]
        others = [peak(audio, center, h*MS, floor) for h in (5, 15)]
        controls = [peak(audio, center+j*25*MS, 10*MS, floor) for j in range(-4, 5) if j]
        shift = None
        if main and all(controls):
            shift = int(main[1] > max(x[1] for x in controls))

        def error(x):
            return x[0]-b.start if x else inf

        errors = (error(main), center-b.start, latest-b.start, *map(error, others))
        separate = True
        if main:
            overlaps += center-10*MS <= ends
            ends = center+10*MS
            separate = center-10*MS > last_kept
            if separate:
                last_kept = ends
        rail = bool(main and main[2])
        second = bool(main and abs(b.times[1]-center) <= 10*MS)
        results.append((errors, rail, a.credit != b.credit, separate, second, shift))
        if details:
            print("linked", row, b.row, "peak sample", main[0] if main else None,
                  "sample errors", *errors, "rails", rail,
                  "single", a.credit != b.credit, "second", second, "shift win", shift)
    print("queries", len(issued), "outside audio or floor", outside, "unverified", unknown,
          "linked", len(results), "overlaps", overlaps, "reference exclusions", len(truth)-len(results))
    return results


def describe(label, rows):
    if not rows:
        print(label, 0)
        return
    e = [r[0] for r in rows]
    hits = [sum(abs(x) <= MS for x in col) for col in zip(*e)]
    errors = [round(median(map(abs, col))/MS, 5) for col in zip(*e)]
    change = [(sum(abs(x[0]) <= MS < abs(x[j]) for x in e),
               sum(abs(x[j]) <= MS < abs(x[0]) for x in e)) for j in (1, 2)]
    print(label, len(rows), "hits", hits, "median ms", errors, "gain/loss", change,
          "worst ms", round(max(abs(x[0]) for x in e)/MS, 5))


def supports(audio, marks, lag, floor):
    # Evaluate only after the main peak has been picked. Use the same lag for all marks.
    wins = []
    for t in marks:
        levels = [peak(audio, t+lag+5*k*MS, MS//2, floor) for k in range(-4, 5)]
        if not all(levels):
            return None
        heights = [p[1] for p in levels]
        wins.append(heights[4] > max(heights[:4]+heights[5:]))
    return sum(wins)


def alternatives(audio, center, lag, marks, floor):
    """Post hoc only. Use the first four projected marks, including the candidate."""
    lo = center-10*MS
    pad = MS//2
    audio.seek(lo-pad)
    wave = list(map(abs, audio.read(20*MS+2*pad+1, dtype="int16").tolist()))
    kept, tried = [], 0
    for k in range(20*MS+1):
        local = wave[k:k+2*pad+1]
        if local.index(max(local)) != pad:
            continue
        tried += 1
        delta = k-10*MS
        if supports(audio, marks[:4], lag+delta, floor) == 4:
            kept.append(center+delta)
    return tried, kept


def audit(audio, a, b, right, center, point, floor, counts, details):
    tried, accepted = alternatives(audio, center, center-a.start, a.times, floor)
    counts["maxima"] += tried
    counts["survivors"] += len(accepted)
    counts["any"] += bool(accepted)
    counts["spread>2ms"] += len(accepted) > 1 and accepted[-1]-accepted[0] > 2*MS
    if b:
        counts["inside"] += any(abs(x-b.start) <= MS for x in accepted)
        counts["outside"] += any(abs(x-b.start) > MS for x in accepted)
    if details:
        projected = [point+x-a.start for x in a.times[:4]]
        near = [[z.row for z in right if any(abs(v-t) <= MS for v in z.times)]
                for t in projected]
        print("rivals", a.file, a.row, "offsets from", "reference" if b else "peak",
              [x-(b.start if b else point) for x in accepted],
              "B labels", near, "any", sum(map(bool, near)), "same row",
              max(Counter(row for group in near for row in group).values(), default=0))


def check(audio, queries, links, calls, details):
    """Post hoc checks. Results never feed back into issue()."""
    floor, issued = issue(audio, queries, links[:3])
    truth = {a.row: b for a, b in links[3:]}
    left = {a.row: a for a in calls if a.file == links[0][0].file}
    right = [a for a in calls if a.file == links[0][1].file]
    starts = dict((row, t) for t, row in queries)
    prev_end = -1
    results, report = [], defaultdict(Counter)
    for row, center, _, main in issued:
        b = truth.get(row)
        t = starts[row]
        group = "reference" if b else "unverified"
        counts = report[group]
        counts["queries"] += 1
        if not main:
            counts["edge"] += 1
            continue
        point, level, rail = main
        lag = point-t
        counts["rail"] += rail
        counts["overlap"] += center-10*MS <= prev_end
        prev_end = center+10*MS
        nearby = [y.row for y in right if abs(y.start-point) <= MS]
        counts["near"] += bool(nearby)
        counts["other marks in search"] += sum(abs(v-center) <= 10*MS
            for y in right for i, v in enumerate(y.times) if y != b or i != 0)
        rivals = [peak(audio, center+j*25*MS, 10*MS, floor) for j in range(-4, 5) if j]
        if all(rivals):
            counts["eligible"] += 1
            counts["win"] += level > max(x[1] for x in rivals)
        errors = []
        if b:
            past = sorted((a.start, y.start-a.start) for a, y in links
                          if a.times[-1] < t-100*MS and y.times[-1] < center-100*MS)
            if len(past) < 3:
                raise ValueError("Insufficient prior calls")
            lags = [v for _, v in past[-3:]]
            errors = [point-b.start, t+lags[-1]-b.start, t+median(lags)-b.start]
            results.append((errors,))
        scores = []
        if row in left and len(left[row].times) >= 4:
            scores = [supports(audio, left[row].times[1:4], d, floor)
                      for d in [lag, center-t, *(lag+j*MS for j in (-50, -25, 25, 50))]]
        if scores and None not in scores:
            counts["complete"] += 1
            audit(audio, left[row], b, right, center, point, floor, counts, details)
            for label, val in zip(("peak", "clock", "-50", "-25", "+25", "+50"), scores):
                counts[label] += val == 3
        if details:
            print("check", links[0][0].file, row, group, "near", nearby,
                  "sample errors", *errors, "supported marks", *scores)
    return results, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    files, queries, calls = inputs(args.folder)
    pairs = references(calls)
    print("order peak10 median latest peak5 peak15")
    for reverse in (False, True):
        total = []
        for source, dest in PAIRS:
            links = pairs[source, dest]
            if reverse:
                source, dest = dest, source
                links = [(b, a) for a, b in links]
            print(source, "to", dest)
            with sf.SoundFile(files[dest]) as audio:
                rows = evaluate(audio, queries[source], links, args.details)
            describe(source, rows)
            total.extend(rows)
        describe("reverse" if reverse else "primary", total)
        describe("off rails", [r for r in total if not r[1]])
        describe("single", [r for r in total if r[2]])
        describe("other", [r for r in total if not r[2]])
        describe("disjoint", [r for r in total if r[3]])
        print("second inside", sum(r[4] for r in total), "shift wins", dict(Counter(r[5] for r in total)))

    print("post hoc order peak10 updated-latest updated-median")
    totals, groups = [], defaultdict(Counter)
    for source, dest in PAIRS:
        with sf.SoundFile(files[dest]) as audio:
            rows, counters = check(audio, queries[source], pairs[source, dest], calls, args.details)
        describe(source, rows)
        totals.extend(rows)
        for name, counts in counters.items():
            print(source, name, dict(counts))
            groups[name].update(counts)
    describe("both", totals)
    for name, counts in groups.items():
        print("both", name, dict(counts))


if __name__ == "__main__":
    main()
