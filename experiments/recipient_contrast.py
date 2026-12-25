"""Exploratory three-recipient comparison. CSV header is row 1."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple


START = {"a": 47147, "b": 52995, "c": 61032}
HASH = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


class Case(NamedTuple):
    tag: str
    hour: int
    rows: tuple
    band: int
    phase: str
    run: int
    deeper: int
    marked: int
    underway: bool
    shared: float
    errors: tuple
    direction: float

    @property
    def gain(self):
        return self.shared - self.errors[self.marked]


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected S23 original CSV")
    tags = {k: [] for k in START}
    with path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            k = r["tagid"][-1]
            if r["tagid"] != "sw05_199"+k or k not in tags:
                continue
            # The pinned subset has complete regular series starting at 30 min.
            if round(float(r["sfromtot"])) != 1800+60*len(tags[k]):
                raise ValueError("Unexpected coverage")
            tags[k].append((i, float(r["depth"]), int(r["buzz"])))

    for k, series in tags.items():
        skipped = Counter()
        for i, (loc, depth, _) in enumerate(series):
            if depth < 50:
                skipped["shallow"] += 1
                continue
            if not i or series[i-1][1] < 50:
                run = loc
            if i < 2 or i+2 >= len(series):
                skipped["past" if i < 2 else "future"] += 1
                continue
            donors = []
            for j in sorted(set(tags)-{k}):
                n = i + (START[k]-START[j])//60 - 2
                if not 0 <= n < len(tags[j])-1:
                    break
                row, z, buzz = tags[j][n]
                donors.append((row, (z+tags[j][n+1][1])/2, buzz))
            if len(donors) < 2:
                skipped["coverage"] += 1
                continue
            if donors[0][2] == donors[1][2]:
                skipped["both" if donors[0][2] else "neither"] += 1
                continue
            change = depth-series[i-2][1]
            base = max(0, depth+change/2)
            f = [min(base+10, max(base-10, z)) for _, z, _ in donors]
            if abs(f[1]-f[0]) < 10:
                skipped["low contrast"] += 1
                continue
            deeper = int(f[1] > f[0])
            marked = donors[1][2]
            target, actual, _ = series[i+2]
            errors = tuple(abs(actual-x) for x in f)
            shared = abs(actual-mean(f))
            phase = "up" if change <= -30 else "down" if change >= 30 else "level"
            yield Case(k, (START[k]+1800+60*i)//3600,
                       (loc, donors[0][0], donors[1][0], target),
                       (depth >= 200)+(depth >= 500), phase, run, deeper, marked,
                       change*(donors[marked][1]-depth) > 0, shared, errors,
                       shared if change == 0 else errors[deeper if change > 0 else 1-deeper])
        print("excluded", k, len(series), dict(skipped))


def rotation(rows, ordered):
    # Average over all offsets: each label visits each row exactly once.
    groups = defaultdict(list)
    for r in rows:
        groups[r.deeper if ordered else None].append(r)
    gains = []
    movable = 0
    for group in groups.values():
        p = mean(r.marked for r in group)
        if 0 < p < 1:
            movable += len(group)
        gains.extend(r.shared-(1-p)*r.errors[0]-p*r.errors[1] for r in group)
    return mean(gains), movable


def describe(rows):
    return tuple(round(mean(x), 4) for x in zip(*(
        (r.shared, r.errors[r.marked], r.gain, r.shared-r.direction) for r in rows)))


def compare(label, rows, coarse=False, details=False):
    cells = defaultdict(lambda: {k: [] for k in START})
    for r in rows:
        cells[(r.phase, None if coarse else r.band)][r.tag].append(r)
    estimates = {k: [] for k in START}
    kept = {k: [] for k in START}
    mobile = {k: Counter() for k in START}
    for key, by_tag in sorted(cells.items()):
        if details:
            print("cell", key, {k: (len(g), describe(g)) for k, g in by_tag.items()})
        if not all(by_tag.values()):
            continue
        for k, group in by_tag.items():
            kept[k].extend(group)
            values = [mean(r.gain for r in group), mean(r.shared-r.direction for r in group)]
            for ordered in (False, True):
                gain, n = rotation(group, ordered)
                mobile[k][ordered] += n
                values.append(gain)
            estimates[k].extend([values]*len(by_tag["c"]))
    if not kept["c"]:
        print(label, "no common cells")
        return
    scores = {k: list(map(mean, zip(*v))) for k, v in estimates.items()}
    contrast = [c-(a+b)/2 for a, b, c in zip(*scores.values())]
    print(label, "n", [len(g) for g in kept.values()], "c hours",
          sorted({r.hour for r in kept["c"]}), "advantage", *map(round4, contrast))
    if details:
        for k in START:
            print("weighted", k, *map(round4, scores[k]), "movable", dict(mobile[k]))
        print("matched c", [(r.rows[0], round4(r.gain), round4(r.shared-r.direction))
                            for r in kept["c"]])
        return sorted({r.hour for r in kept["c"]})


def round4(x):
    return f"{x:.4f}"


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--minus-two-hours"]):
        sys.exit("Expected CSV [--minus-two-hours]")
    if sys.argv[2:]:
        for tag in START:
            START[tag] -= 7200
    cases = list(extract(Path(sys.argv[1])))
    print("raw and cell columns: shared MAE, cue MAE, gain, direction gain")
    for k in START:
        group = [r for r in cases if r.tag == k]
        print("raw", k, len(group), describe(group))
        # Post hoc concentration check. Runs use all recipient depth rows,
        # including minutes that never qualified as forecast opportunities.
        runs = defaultdict(list)
        for r in group:
            runs[r.run].append(r.gain)
        print("runs", k, len(runs), "equal-run gain", round4(mean(map(mean, runs.values()))))
        if k == "c":
            for start, gains in runs.items():
                rest = [r.gain for r in group if r.run != start]
                print("c run", start, len(gains), round4(mean(gains)),
                      "without", round4(mean(rest)) if rest else "undefined")
    print("weighted gains and contrasts: cue, direction, rotated, ordered rotation")
    hours = compare("primary", cases, details=True)
    for hour in hours or []:
        compare(f"omit {hour}", [r for r in cases if r.hour != hour])
    compare("phase only", cases, coarse=True)
    compare("no prior", [r for r in cases if not r.underway])
    for r in cases:
        print("case", r)
