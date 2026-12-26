"""T-3348. From the source, audit the nominal issue locators, cues and endpoints.
Rescore the submitted probabilities, without fitting a model. Standard library.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from csv import DictReader
import hashlib
from math import log
from statistics import fmean, median
import sys

S = 1_000_000
# Local trim endpoints, then offset in hundredths of seconds.
VIEW = {
    '254a': (15036, None, 4016400), '254b': (17469, None, 3773100), '254c': (17145, None, 3805500),
    '119a': (697, 33363, 0), '119b': (0, 31572, 187017),
    '061b': (0, 26738, 0), '061c': (0, 21743, 383384),
    '078a': (0, 35538, 0), '078b': (642, 18930, 122422),
    '090a': (0, 36851, 0), '090b': (0, 32423, 144972),
    '091a': (0, 31504, 0), '091b': (5373, 29500, 201147),
    '140a': (None, None, 0), '140b': (None, None, 209346),
    '215a': (None, None, 0), '215b': (None, None, 1357005),
}


def rebuild(path, tags):
    with open(path, 'rb') as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if digest != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError("Unexpected S429C release")
    times = {tag: set() for tag in tags}
    with open(path, encoding="ascii") as f:
        next(f)
        for row in f:
            _, time, label, _ = row.split()
            tag = label.strip('"')
            if tag in tags:
                lo, hi, shift = VIEW[tag[-4:]]
                t = round(float(time) * S)
                if (lo is None or t >= lo*S) and (hi is None or t <= hi*S):
                    times[tag].add(t + shift * 10000)
    runs = defaultdict(list)
    for tag, ts in times.items():
        for t in sorted(ts):
            if not runs[tag] or t - runs[tag][-1][-1] >= 480*S:
                runs[tag].append([])
            runs[tag][-1].append(t)
    return runs


def check(row, runs):
    b = runs[row["B"]][int(row["run_B"])-1]
    tick = b[0] + int(row["minute"]) * 60*S
    t = b[bisect_left(b, tick)]
    if t > tick + 5*S or runs[row["B"]][-1][-1] < t + 1080*S:
        raise ValueError("trigger or follow-up")
    # Test the boundary directly in the 18 minutes after the issue.
    window = [q for run in runs[row["B"]] for q in run if t <= q <= t + 1080*S]
    ends = [q for q, next_q in zip(window, window[1:] + [t + 1080*S])
            if q <= t + 600*S and next_q - q >= 480*S]
    if int(row["end"]) != bool(ends):
        raise ValueError("endpoint")
    a = runs[row["A"]][int(row["run_A"])-1]
    bins = [[] for _ in range(4)]
    for q in a:
        i = (q - t + 330*S) // (60*S)
        if 0 <= i < 4:
            bins[i].append(q)
    L = []
    for marks in bins:
        gaps = [v-u for u, v in zip(marks, marks[1:]) if 250000 <= v-u <= 2500000]
        if len(gaps) < 10:
            raise ValueError("pace coverage")
        L.append(log(median(gaps)))
    if max(abs(L[2]-L[3]-float(row['cue'])), abs(L[0]-L[1]-float(row['old']))) > 1e-12:
        raise ValueError("pace contrast")
    return t in ends


def audit(path, csvfile):
    with open(csvfile, newline='', encoding='utf-8') as f:
        data = list(DictReader(f))
    runs = rebuild(path, {row[tag] for row in data for tag in ('A', 'B')})
    scores, seen, immediate = defaultdict(dict), set(), set()
    names = ['own', 'rival', 'recent', 'displaced']
    missed = Counter()
    for row in data:
        issue = (row['B'], row['run_B'], row['minute'])
        day = row['B'][:8]
        group = 'sw15_090' if day == 'sw15_091' else day
        if group != row['held'] or (issue, row['A']) in seen:
            raise ValueError("block or duplicate")
        seen.add((issue, row['A']))
        if check(row, runs):
            immediate.add(issue)
        losses = []
        for name in names:
            p, y = float(row[name]), int(row['end'])
            error = (p >= .5) != y
            if not 0 <= p <= 1 or error != int(row["miss_" + name]):
                raise ValueError("probability or miss")
            missed[name] += error
            losses.append((p-y)**2)
        scores[group].setdefault(issue, []).append(losses)
    # Average within issues before averaging issues within blocks.
    loss = [fmean(fmean(fmean(r[i] for r in rows) for rows in block.values())
                  for block in scores.values()) for i in range(4)]
    print("blocks issues rows last-at-issue", len(scores), sum(map(len, scores.values())), len(data), len(immediate))
    print("losses", *(f"{v:.6f}" for v in loss), "gain %", f"{100*(1-loss[2]/loss[1]):+.4f}")
    print("misses", *(missed[name] for name in names))


if __name__ == "__main__":
    audit(*sys.argv[1:])
