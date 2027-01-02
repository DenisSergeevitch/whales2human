'''Independent coverage recount for the frozen S06 recovery-clock sample.'''
from bisect import bisect_left
from hashlib import file_digest
from itertools import combinations
from math import log
from pathlib import Path
from sys import argv

import numpy as np
from scipy.io import loadmat

GROUPS = [
    ("2014-04-29", ("119a", 0, 334700), ("119b", 187017, 316200)),
    ("2015-03-19", ("078a", 0, 356000), ("078c", 246684, 163160)),
    ("2015-03-31", ("090a", 0, None), ("090b", 144972, 324850)),
    ("2015-04-01", ("091a", 0, None), ("091b", 201147, None)),
]
MANIFEST = Path(__file__).with_name("after-tagging") / "inputs.sha256"


def locate(tag, limit, folder, pins):
    year = 14 if tag.startswith("119") else 15
    file = folder / f"sw{year}_{tag}prh10.mat"
    with file.open("rb") as raw:
        assert file_digest(raw, "sha256").hexdigest() == pins[file.name]
    mat = loadmat(file, variable_names=("p", "fs"))
    assert mat["fs"].item() == 10
    p = mat["p"][:, 0]
    last = np.flatnonzero(~(p < 10))[-1]
    stop = min(last + 1, limit if limit is not None else len(p))
    p = p[:stop].copy()
    if tag == "091a":
        p[64020:64621] = np.nan
    finite = np.isfinite(p)

    # Work outward from deep samples to identify the enclosing 10 m run.
    barriers = np.flatnonzero(~finite | (p < 10))
    deep = np.flatnonzero(finite & (p >= 200))
    right_barriers = np.unique(np.searchsorted(barriers, deep, side="right"))
    bad = np.flatnonzero(~finite).tolist()
    events = {}
    for j in right_barriers:
        if j == 0 or j == len(barriers):
            continue
        before, after = barriers[j - 1], barriers[j]
        start = before + 1
        if start < 600 or not (p[before] < 10 and p[after] < 10):
            continue
        k = bisect_left(bad, after)
        end = bad[k] if k < len(bad) else len(p)
        if after + 18000 >= end:
            continue
        events[int(after)] = (int(after - start), float((p[start:after] - 10).sum()))
    return events


def swappable(events):
    ranking = []
    for a, b in combinations(sorted(events), 2):
        duration_a, work_a = events[a]
        duration_b, work_b = events[b]
        ratio = max(work_a, work_b) / min(work_a, work_b)
        if b - a <= 108000 and abs(duration_a - duration_b) <= 6000 and ratio <= 1.5:
            distance = (b - a) / 108000 + abs(duration_a - duration_b) / 6000 + log(ratio) / log(1.5)
            ranking.append((distance, a, b))
    used = set()
    for _, a, b in sorted(ranking):
        if not ({a, b} & used):
            used.update((a, b))
    return used


def recount(folder):
    pins = {Path(name).name: digest for digest, name in
            (line.split() for line in MANIFEST.read_text(encoding="utf-8").splitlines())}
    totals = []
    for date, a, b in GROUPS:
        stream = []
        matched = {}
        for tag, offset, limit in (a, b):
            events = locate(tag, limit, folder, pins)
            matched[tag] = swappable(events)
            for index in events:
                step = 1123 if tag == "091a" and index > 64320 else 0
                stream.append((10 * index + offset + step, tag, index))

        previous = []
        paired = eligible = 0
        for time, tag, index in sorted(stream):
            match = next((j for j in reversed(range(len(previous)))
                          if previous[j][1] != tag and time - previous[j][0] <= 72000), None)
            if match is None:
                previous.append((time, tag, index))
                continue
            _, old_tag, old_index = previous.pop(match)
            paired += 1
            eligible += int(old_index in matched[old_tag] and index in matched[tag])
        totals.append((paired, eligible))
        print(f"{date} arrival pairs={paired}, with two matched rests={eligible}")
    assert totals == [(4, 4), (2, 1), (5, 1), (4, 3)], totals
    print("Verified 9 of 15 paired arrivals across four dates. No departure outcomes read.")


if __name__ == "__main__":
    recount(Path(argv[1]))
