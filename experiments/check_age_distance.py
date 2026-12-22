"""Independent T-320 audit: PDF drawing operators, Fig S8D clock and S05 workbook."""
import hashlib
import itertools
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import openpyxl
from pypdf import PdfReader

Y = {"YoY", "Ariel", "Accra", "Aurora"}
# Fig 4E painting order, distinct from the rows' physical order.
ORDER = ("Rounder", "Aurora", "Ariel", "Atwood", "Fruit", "Accra",
         "YoY", "Soursop", "Snow", "Lady", "Allan")
SCALE = 25716  # One .0005 pt step is 20 units, a half step is 10.


def video(pdf):
    doc = PdfReader(pdf)
    source = doc.pages[15].get_contents().get_data().decode("latin1")
    cells = re.split(r"84\.723 ([\d.]+) cm 0 0 m\s+\.317 0 l\s+f", source)
    dots = []
    for i, whale in enumerate(ORDER):
        origin = float(cells[4*i+1])
        # Center midway between the first and fifth poles of the filled ellipse.
        for x, y, curves in re.findall(
                r"q\s+1 0 0 1 ([\d.]+) ([\d.]+) cm 0 0 m\s+([^qQ]{180,350}?) c\s+f\s+Q",
                cells[4*i+4]):
            height = float(curves.split(" c")[3].split()[-1])
            distance = max(0, round((float(y) + height / 2 - origin) * 2000))
            xs = [float(c.split()[-2]) for c in curves.split(' c')]
            center = float(x)+(max(xs)+min(xs))/2
            dots.append((center, whale, distance * 20))
    frames = []
    for x, whale, distance in sorted(dots):
        if not frames or x - frames[-1][0] > .01:
            frames.append((x, {}))
        assert whale not in frames[-1][1]
        frames[-1][1][whale] = distance

    # Directly use the times of the visible (small) dots of the foreground
    # S8D trace, matched by rank within the two stretches. Check spacing.
    timeline = doc.pages[29].get_contents().get_data().decode("latin1")
    start = timeline.rindex("480.562 544.432 cm")
    end = timeline.rindex("534.237 544.432 cm")
    times = []
    for text, tick, minute in ((timeline[start:end], 480.562, 24),
                               (timeline[end:], 534.237, 176)):
        xs = re.findall(r"q\s+1 0 0 1 ([\d.]+) [\d.]+ cm 0 0 m\s+\.11[56] [^qQ]{20,100}?\s+f\s+Q", text)
        times.extend(sorted(60 * minute + (float(x) - tick) * 180 / 10.783 for x in xs))
    assert (len(dots), len(frames), len(times)) == (4229, 543, 542)
    for (x, row), t in zip(frames, times):
        offset = 1416.363 if x < 230 else 10473.915
        assert abs(t - offset - (x - (94.232 if x < 230 else 248.654)) / .18007) < .025
    print("4E points, frames, matched to S8D", len(dots), len(frames), len(times))
    by_rank = [(t, row) for t, (_, row) in zip(times, frames)]
    by_axis = [((1416.363 + (x-94.232)/.18007 if x < 230 else 10473.915 + (x-248.654)/.18007),
                {w: d}) for x, w, d in dots]
    return by_axis, by_rank


def audio(xlsx):
    book = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    spans, fifths = defaultdict(list), []
    for i, r in enumerate(book.active.iter_rows(min_row=3, values_only=True), 2):
        k = int(r[0][-3:])
        if k in (282, 283, 292):
            t = r[3] + {282: 1185, 283: 1618, 292: 9800}[k]
            spans[k].append(t)
            if all(g > 0 for g in r[4:8]):
                fifths.append((t + sum(r[4:8]), i, k, sum(r[4:8])))
    book.close()
    return spans, fifths


def decisions(frames, audio_data, lead):
    spans, fifths = audio_data
    rows = []
    for t in itertools.chain(range(1420, 2070, 10), range(10480, 10640, 10)):
        b = t - lead
        files = [k for k, v in spans.items() if min(v) <= b - 10 and max(v) >= b]
        if len(files) != 1:
            continue
        mark = max((m for m in fifths if m[2] in files and b-10 < m[0] <= b), default=None)
        if not mark:
            continue
        tracks = {}
        for w in ORDER[:-1]:
            values = []
            for s in (t-13, t-3, t+10):
                options = [(abs(sec-s), sec, f[w]) for sec, f in frames
                           if w in f and abs(sec-s) <= 1]
                if options:
                    values.append(min(options)[2])
            if len(values) == 3:
                early, last, actual = values
                tracks[w] = max(0, (3 * last - early)//2), actual, last
        if min(len(Y & tracks.keys()), len(tracks.keys() - Y)) < 2:
            continue
        pairs = []
        for young, old in itertools.product(sorted(Y & tracks.keys()), sorted(tracks.keys() - Y)):
            p, z, h = tracks[young]
            a, v, u = tracks[old]
            pairs.append((young, old, p, a, z - v, h - u))
        rows.append((t, mark[1], mark[3], pairs))
    return rows


def recount(rows, transcript=None):
    estimates, limits = [], []
    comparisons = {}
    stamps = {}
    for t, row, span, pairs in rows:
        q = SCALE * min(.25, max(0, (1-span)/2))
        losses, delta = [], {}
        for y, a, p, r, actual, hold in pairs:
            pred = (hold, p-r, max(0, p-q)-r, max(0, p-SCALE/4)-r, max(0, p-q)-max(0, r-q))
            errors = [abs(x-actual)/SCALE for x in pred]
            losses.append(errors)
            comparisons[t, y, a] = [actual/SCALE, pred[1]/SCALE, pred[2]/SCALE, *errors]
            delta[y, a] = errors[1] - errors[2]
        # Allan never enters a scored pair, representing no exclusion.
        shifts = [fmean(v for k, v in delta.items() if w not in k) for w in ORDER]
        limits.append((min(shifts), max(shifts)))
        estimates.append(list(map(fmean, zip(*losses))))
        stamps[t] = (row, span, len(pairs), fmean(delta.values()), min(shifts), max(shifts))
    print(len(rows), "times", len(comparisons), "pairs, MAEs and caller bounds",
          *(round(fmean(col), 7) for col in zip(*estimates)),
          *(round(fmean(col), 7) for col in zip(*limits)))
    if transcript is None:
        return
    for line in transcript.splitlines():
        cols = line.split()
        if not cols:
            continue
        if cols[0] == "pair":
            expected = comparisons.pop((int(cols[1]), cols[2], cols[3]))
            values = cols[4:]
        elif cols[0].isdigit() and len(cols) == 9:
            expected = stamps.pop(int(cols[0]))
            values = cols[2:4] + cols[5:]
        else:
            continue
        if any(abs(x-float(v)) > 5.01e-8 for x, v in zip(expected, values, strict=True)):
            raise ValueError(line)
    if comparisons or stamps:
        raise ValueError("Incomplete --details transcript")


def step_check(rows):
    # Independent dense integer grid. Every possible bend is at an integer.
    levels = range(SCALE // 4, -1, -1)
    best = [0.] * len(levels)
    free = 0
    # Increasing spans, decreasing reductions, reverse of the main recurrence.
    def by_span(r):
        return r[2]

    for _, tied in itertools.groupby(sorted(rows, key=by_span), key=by_span):
        best = list(itertools.accumulate(best, min))
        for _, _, _, pairs in tied:
            terms = [(p, r + actual) for _, _, p, r, actual, _ in pairs]
            loss = [sum(abs(max(0, p-q) - z) for p, z in terms) / len(pairs)
                    for q in levels]
            best = [b + e for b, e in zip(best, loss)]
            free += min(loss)
    print("monotone and free", *(round(x / (SCALE * len(rows)), 7) for x in (min(best), free)))


def main():
    pdf, xlsx, transcript = map(Path, sys.argv[1:])
    for path, sha in ((pdf, "8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0"),
                      (xlsx, "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Unexpected input {path.name}")
    main_frames, alt_frames = video(pdf)
    events = audio(xlsx)
    details = transcript.read_text(encoding="ascii")
    for lead in (65, 5):
        block = details.split(f"lead {lead} audio exclusions")[1].split("clock positive")[0]
        print("lead", lead, "Fig 4E then S8D")
        rows = decisions(main_frames, events, lead)
        recount(rows, block)
        step_check(rows)
        recount(decisions(alt_frames, events, lead))
    print("All printed contrasts, errors and time-level gains and bounds match Fig 4E.")


if __name__ == "__main__":
    main()
