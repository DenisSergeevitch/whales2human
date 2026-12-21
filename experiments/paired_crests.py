import csv
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from itertools import groupby, pairwise
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buzz_peaks as source


def openings(path, records):
    bins = defaultdict(list)
    with zipfile.ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_ltab.csv") as f:
        for i, r in enumerate(csv.DictReader(io.TextIOWrapper(f)), 2):
            tag = r["ind"]
            if tag in source.CORRECTION:
                rate = float(r["clickrate"]) if r["clickrate"] != "NA" else math.nan
                bins[tag].append((round(float(r["sfromtot"]), 6), i,
                                  round(float(r["duration"]), 6), rate, r["filtBool1"] == "TRUE"))
    used = set()
    data = {}
    for day, rows in records.items():
        for b in rows:
            origin = source.seconds(source.ON[day][b.tag]) + source.CORRECTION[b.tag]
            start = round(b.start - origin, 6)
            end = round(b.end - origin, 6)
            seq = sorted(x for x in bins[b.tag] if start <= x[0] < end)
            if not seq:
                continue
            for x in seq:
                assert x[1] not in used
                used.add(x[1])
            if (seq[0][0] == start and 0 < seq[0][2] <= .5
                    and round(seq[-1][0] + seq[-1][2] - end, 6) == .01
                    and all(round(x[0] + x[2], 6) == y[0] and y[2] == .5
                            for x, y in pairwise(seq))):
                data[b.key] = [x[3] if x[4] else math.nan for x in seq if x[2] == .5]
    print("marks covered bins", sum(map(len, records.values())), len(data), len(used))
    return data


def multiple(x, strict):
    levels = x if strict else [k for k, _ in groupby(x)]
    return int(sum(a < b > c for a, b, c in zip(levels, levels[1:], levels[2:])) >= 2)


def cases(day, rows, data, n=8, strict=False, shift=0, quiet=False, unique=False):
    counts = Counter()
    seen = set()
    previous = {}
    runs = [(source.seconds(a), source.seconds(b)) for a, b in source.RUNS.get(day, [])]
    stop = source.seconds(source.OFF[day]) if runs else math.inf
    result = []

    def select(b, p):
        t = b.start
        if t >= stop:
            return "off"
        if not p or not 0 < round(t - p.end, 6) <= 600:
            return "history"
        others = sorted((x for x in rows if x.tag != b.tag and x.start + shift <= t),
                        key=lambda x: -x.start)
        if not others or (len(others) > 1 and others[0].start == others[1].start):
            return "absent_or_tied"
        a = others[0]
        age = round(t - a.end - shift, 6)
        if not 30 <= age <= 600 or a.start + shift < p.end:
            return "timing"
        if a.key in seen:
            return "reuse"
        seen.add(a.key)
        if quiet and any(p.start <= end and start <= t for start, end in runs):
            return "run"
        if unique and any(x.tag != y.tag and abs(x.start - y.start) <= 2
                          for x in (a, p, b) for y in rows):
            return "competing"
        history = []
        for role, x in zip("PAB", (p, a, b)):
            if x.key not in data:
                return role + "_coverage"
            rates = data[x.key][:n]
            if len(rates) < n:
                return role + "_short"
            if not all(math.isfinite(v) and v >= 0 for v in rates):
                return role + "_quality"
            label = multiple(rates, strict)
            if role == "B":
                result.append((b, a, p, history, cue, label))
                return "scored"
            movement = [x.pitch, x.effort, x.speed, x.depth]
            if not all(map(math.isfinite, movement)):
                return role + "_motion"
            history.extend(movement + [math.log(x.duration), math.log(t - p.end if role == "P" else age),
                                       mean(rates), max(rates)])
            if role == "P":
                history.append(label)
            else:
                cue = label
                history.extend([abs(a.depth - p.depth), int(any(start <= t for start, _ in runs))])

    for b in sorted(rows, key=lambda x: (x.start, x.key)):
        counts[select(b, previous.get(b.tag))] += 1
        previous[b.tag] = b
    print(day, len(rows), dict(counts))
    return result


def score(train, test, details):
    features = np.array([r[3] for r in train + test])
    scale = features[:len(train)].std(axis=0)
    features /= np.where(scale, scale, 1)
    donors, targets = features[:len(train)], features[len(train):]
    cue, outcome = np.array([r[4:] for r in test]).T
    guesses = []
    for width in (9, features.shape[1]):
        distances = ((targets[:, None, :width] - donors[:, :width]) ** 2).sum(axis=2)
        nearest = distances.argsort(kind="stable")[:, :10]
        local, base = np.array([r[4:] for r in train])[nearest].mean(axis=1).T
        guesses.append(base)
    for band in (None, False, True):
        displaced = cue.copy()
        if band is not None:
            groups = defaultdict(list)
            for i, (_, a, *_) in enumerate(test):
                key = (a.tag, a.depth // 300, a.duration >= 10) if band else a.tag
                groups[key].append(i)
            for indices in groups.values():
                indices.sort(key=lambda i: test[i][1].start)
                displaced[indices] = np.roll(cue[indices], 1)
            print("changed", int(sum(displaced != cue)))
        guesses.append(np.clip(base + .1 * (displaced - local), 0, 1))
    loss = (np.array(guesses).T - outcome[:, None]) ** 2
    available = set(np.flatnonzero(cue == 0))
    contrasts = []
    for i, (b, a, p, _, z, y) in enumerate(test):
        controls = [j for j in available if test[j][0].tag == b.tag]
        if z and controls:
            j = min(controls, key=lambda j: (sum((targets[i] - targets[j]) ** 2), test[j][0].key))
            available.remove(j)
            contrasts.append(int(y - outcome[j]))
            if details:
                print("match", b.key, test[j][0].key, contrasts[-1])
        if details:
            print("event", p.key, a.key, b.key, z, y, *(round(float(g[i]), 4) for g in guesses))
    print("matched", len(contrasts), sum(contrasts), dict(Counter(contrasts)))
    for tag in sorted({r[0].tag for r in test}) + ["all"]:
        mask = np.array([tag in ("all", r[0].tag) for r in test])
        delta = loss[mask, 2] - loss[mask, 1]
        print(tag, len(delta), cue[mask].sum(), outcome[mask].sum(), (cue[mask]*outcome[mask]).sum(),
              sum(delta < 0), sum(delta > 0), loss[mask].mean(axis=0))
    return loss.mean(axis=0)


def main(path):
    records = source.read(path, True)
    data = openings(path, records)
    for options in ({}, dict(strict=True), dict(n=6), dict(shift=-10), dict(shift=10),
                    dict(quiet=True), dict(unique=True)):
        print("variant", options)
        train = sorted(cases(source.TRAIN, records[source.TRAIN], data, **options), key=lambda r: r[0].key)
        print("training cue outcome", sum(r[4] for r in train), sum(r[5] for r in train))
        scores = []
        for day in (source.JUL1, source.JUL5):
            test = cases(day, records[day], data, **options)
            if test and len(train) >= 10:
                scores.append(score(train, test, not options))
        if len(scores) == 2:
            print("equal", np.mean(scores, axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
