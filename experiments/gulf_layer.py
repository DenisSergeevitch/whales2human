"""T-334. Transfer the two-companion forecast to SWSS Fig. 5.7.6."""
import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from statistics import mean

# Use the reviewed local extractor also when run under python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from trio_choice import gulf_panels

NAMES = ("top", "mid", "low")
PANELS = range(3)


@dataclass(frozen=True)
class Trial:
    b: int
    t: int  # minutes from local midnight
    change: float
    depth: float
    motion: float
    layers: dict
    predictions: dict
    target: float

    @property
    def informative(self):
        x, y = self.predictions.values()
        return abs(x - y) >= 10

    def choose(self, mask):
        marked = [j for j in self.layers if mask & (1 << j)]
        if len(marked) == 1:
            return Case(self, marked[0])


@dataclass(frozen=True)
class Case:
    trial: Trial
    marked: int

    def forecasts(self):
        q = self.trial
        other, = set(q.layers) - {self.marked}
        cue, swap = q.predictions[self.marked], q.predictions[other]
        return q.motion, (cue + swap) / 2, cue, swap

    def errors(self):
        return tuple(abs(f - self.trial.target) for f in self.forecasts())

    @property
    def gain(self):
        _, shared, cue, _ = self.errors()
        return shared - cue


def opportunities(z, shift=0):
    """Align before looking at which donor has a symbol. Shift moves donor clocks."""
    by_minute = defaultdict(list)
    counts = [Counter() for _ in PANELS]
    for b in PANELS:
        a = [j for j in PANELS if j != b]
        for t, d in sorted(z[b].items()):
            m = t - 2 - shift
            if not isfinite(d):
                counts[b]["missing_now"] += 1
            elif d < 50:
                counts[b]["shallow"] += 1
            elif not all(isfinite(z[b].get(t - k, float("nan"))) for k in (1, 2)):
                counts[b]["history"] += 1
            elif not all(isfinite(z[b].get(t + k, float("nan"))) for k in (1, 2)):
                counts[b]["followup"] += 1
            elif not all(isfinite(z[j].get(u, float("nan"))) for j in a for u in (m, m + 1)):
                counts[b]["donors"] += 1
            else:
                change = d - z[b][t - 2]
                motion = max(0, d + change / 2)
                layers = {j: (z[j][m] + z[j][m + 1]) / 2 for j in a}
                pred = {j: min(motion + 10, max(motion - 10, h)) for j, h in layers.items()}
                by_minute[m].append(Trial(b, t, change, d, motion, layers, pred, z[b][t + 2]))
    return by_minute, counts


def select(by_minute, counts, flags):
    rows = []
    for m, trials in sorted(by_minute.items()):
        for q in trials:
            case = q.choose(flags[m])
            if case:
                rows.append(case)
                reason = "kept" if q.informative else "low_contrast"
            else:
                reason = "both" if all(flags[m] & (1 << j) for j in q.layers) else "neither"
            counts[q.b][reason] += 1
    return rows


def summary(label, rows):
    if not rows:
        print(label, "no cases")
        return
    a = Counter((r.trial.b, r.marked) for r in rows)
    b = Counter(r.trial.b for r in rows)
    losses = [mean(v) for v in zip(*(r.errors() for r in rows))]
    # Each marked identity occupies each slot once in all circular rotations.
    rotated = mean(r.errors()[3] + (r.errors()[2] - r.errors()[3]) *
                   a[r.trial.b, r.marked] / b[r.trial.b] for r in rows)
    scores = [*losses, rotated, losses[1] - losses[2]]
    print(label, len(rows), *(f"{v:.5f}" for v in scores),
          sum(r.gain > 0 for r in rows), sum(r.gain < 0 for r in rows))


def challenges(rows, z, flags):
    used, until, disjoint = set(), Counter(), []
    past = []
    for r in rows:
        q = r.trial
        key = (r.marked, q.t - 2)
        if key not in used and until[q.b] <= q.t:
            disjoint.append(r)
            used.add(key)
            until[q.b] = q.t + 2
        # Both donors' intervals before the cue bin, irrespective of which is marked now.
        before = range(q.t - 5, q.t - 2)
        if all(u in z[j] for j in q.layers for u in before):
            n = {j: sum(bool(flags[u] & (1 << j)) for u in before) for j in q.layers}
            f = mean(q.predictions[j] for j in n if n[j] == max(n.values()))
            past.append((abs(q.target - f), r.errors()[2], len(set(n.values())) == 1))
    print("different marked panel-minutes", len({(r.marked, r.trial.t - 2) for r in rows}))
    if past:
        print("history n history_MAE cue_MAE ties", len(past),
              *(round(mean(x), 5) for x in list(zip(*past))[:2]), sum(x[2] for x in past))
    summary("disjoint", disjoint)
    summary("both-deep", [r for r in rows if min(r.trial.layers.values()) >= 50])
    summary("outside", [r for r in rows if r.trial.t + 2 < 736 or r.trial.t - 2 > 860])
    for b in PANELS:
        summary(NAMES[b], [r for r in rows if r.trial.b == b])
        summary("omit-" + NAMES[b], [r for r in rows if r.trial.b != b])
    for hour in sorted({r.trial.t // 60 for r in rows}):
        summary(f"omit-hour-{hour}", [r for r in rows if r.trial.t // 60 != hour])


def minute(col):
    return 660 + (int(col) - 249) * 240 // 717


def placements(columns):
    """For each column choose exactly one reachable minute, then union by panel."""
    options = defaultdict(lambda: {(0, 0)})
    for j, series in enumerate(columns):
        bit = 1 << j
        for x in series:
            m = minute(x - 1)
            assert minute(x + 1) - m in (0, 1)
            choices = [(bit, 0)]
            if minute(x + 1) > m:
                choices.append((0, bit))
            options[m] = {(a | c, b | d) for a, b in options[m] for c, d in choices}
    return options


def bounds(by_minute, columns):
    """Extrema of mean saving. A mark shared by recipients can move only once."""
    options = placements(columns)
    # A state is (occupied panels carried into this minute, number scored so far).
    # Retain low and high sums and three separate minimum recipient counts.
    states = {(0, 0): (0, 0, 0, 0, 0)}
    times = set(by_minute) | set(options)
    for m in range(min(times), max(times) + 2):
        value = {}
        for mask in range(8):
            rows = [r for q in by_minute.get(m, ()) if q.informative and (r := q.choose(mask))]
            value[mask] = (sum(r.gain for r in rows), len(rows),
                           *(sum(r.trial.b == b for r in rows) for b in PANELS))
        new = {}
        for (carry, count), (lo, hi, a, b, c) in states.items():
            for now, later in options[m]:
                g, n, x, y, z = value[carry | now]
                key = later, count + n
                v = lo + g, hi + g, a + x, b + y, c + z
                if key in new:
                    l, h, i, j, k = new[key]
                    v = min(l, v[0]), max(h, v[1]), min(i, v[2]), min(j, v[3]), min(k, v[4])
                new[key] = v
        states = new
    counts = [n for _, n in states]
    low = min(((v[0] / n, n) for (_, n), v in states.items() if n), default=None)
    high = max(((v[1] / n, n) for (_, n), v in states.items() if n), default=None)
    floors = tuple(min(v[i + 2] for v in states.values()) for i in PANELS)
    return (min(counts), max(counts)), floors, low, high


def run(path, threshold, details):
    z, columns, flags = [], [], Counter()
    print("detector", threshold)
    for j, (name, data, cols, minutes) in enumerate(gulf_panels(path, threshold)):
        assert name == NAMES[j] and set(map(minute, cols)) == minutes
        z.append({t: d for d, _, t in data.values()})
        columns.append(cols)
        for t in minutes:
            flags[int(t)] |= 1 << j
        print(name, "samples columns minutes", len(data), len(cols), len(minutes))
    print("n motion shared cue swap rotated gain wins losses")
    for shift in (0, -1, 1):
        pool, counts = opportunities(z, shift)
        rows = select(pool, counts, flags)
        info = [r for r in rows if r.trial.informative]
        for b in PANELS:
            assert sum(counts[b].values()) == len(z[b])
            print("gate", shift, NAMES[b], dict(counts[b]))
        summary(f"all {shift}", rows)
        summary(f"primary {shift}", info)
        summary(f"no-prior {shift}", [r for r in info if
                r.trial.change * (r.trial.layers[r.marked] - r.trial.depth) <= 0])
        if not shift:
            challenges(info, z, flags)
            print("one pixel: n range, panel floors, (lowest gain, n), (highest gain, n)",
                  bounds(pool, columns))
        if details:
            print("case shift B t marked informative depth prior-change marked-layer",
                  "target motion shared cue swap errors-in-same-order")
            for r in rows:
                q = r.trial
                print("case", shift, NAMES[q.b], q.t, NAMES[r.marked], int(q.informative),
                      q.depth, q.change, q.layers[r.marked], q.target, *r.forecasts(), *r.errors())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    for cutoff in (31, 36):
        run(args.figure, cutoff, args.rows)
