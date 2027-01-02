"""Replay T-4230, then give each detector peak unit capacity."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import combinations
import os
from statistics import mean
import subprocess
import sys
from time import monotonic
from types import ModuleType

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMBA_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from numba import njit

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
BLOBS = {
    "echo-ears/arrivals_several.csv": "b1377db7e696ea1f0ade771bd93c2e089f7e64af",
    "echo-ears/lines_several.csv": "618640495387099f75018e20227c1a1f1c4f2b13",
    "echo-ears/after.py": "1f5bf88c1ae7fa077e7b0083d8b597e5316e0798",
    "echo-ears/ears.py": "52be0424b9f1dbd9ff15ef687f8121d38aaa5c1f",
    "ear-vote/results.txt": "d3422364bd5cfdec131a21bca45285851ceea7fb",
    "ear-vote/support.txt": "07bd33b89bb65079f939f4fabbb43db3914edf7a",
}
OFFSETS = np.array([0, -2, -1, 1, 2])
WIDTH = .012
RECEIVERS = "ABCEF"


def read_blob(path):
    data = subprocess.check_output(["git", "show", f"{PIN}:experiments/{path}"])
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data).hexdigest() != BLOBS[path]:
        raise RuntimeError(f"Digest mismatch: {path}")
    return data.decode()


def load_fit_model(inputs):
    ears = ModuleType("pinned_echo_ears")
    sys.modules[ears.__name__] = ears
    # Disable only disk caching: execute the verified Git blob in memory.
    source = inputs["echo-ears/ears.py"].replace("@njit(cache=True)", "@njit")
    exec(compile(source, "experiments/echo-ears/ears.py", "exec"), vars(ears))
    after = inputs["echo-ears/after.py"]
    geometry = next(line for line in after.splitlines() if line.startswith("SEVERAL ="))
    made = "def made(" + after.split("\ndef made(", 1)[1].split("\ndef ", 1)[0]
    definitions = {"np": np}
    exec(compile(geometry + "\n" + made, "experiments/echo-ears/after.py", "exec"),
         definitions)
    return ears, definitions["SEVERAL"], definitions["made"]


def read_observations(inputs, geometry):
    peaks, lines = defaultdict(list), defaultdict(list)
    for row in csv.DictReader(inputs["echo-ears/arrivals_several.csv"].splitlines()):
        peaks[row["microphone"]].append(float(row["s"]))
    for row in csv.DictReader(inputs["echo-ears/lines_several.csv"].splitlines()):
        lines[row["microphone"]].append({
            "mid": float(row["middle"]), "ms": float(row["echo"]),
            "way": float(row["drift"]), "at": np.array(row["clicks"].split(), float),
        })
    assert "".join(geometry) == RECEIVERS
    assert all(len(peaks[m]) >= 2 and peaks[m] == sorted(peaks[m]) for m in RECEIVERS)
    return {m: np.array(peaks[m]) for m in RECEIVERS}, lines


def distinct_count(predictions, peaks):
    prediction = mark = matches = 0
    while prediction < len(predictions) and mark < len(peaks):
        delta = peaks[mark] - predictions[prediction]
        if delta < -WIDTH:
            mark += 1
        elif delta > WIDTH:
            prediction += 1
        else:
            prediction += 1
            mark += 1
            matches += 1
    return matches


@njit
def prefix_count(predictions, peaks):
    """Maximum count over noncrossing pairs in prefixes of the two sequences."""
    previous = np.zeros(len(peaks) + 1, np.int64)
    current = previous.copy()
    for prediction in predictions:
        for i, peak in enumerate(peaks, 1):
            best = max(previous[i], current[i - 1])
            if abs(peak - prediction) <= WIDTH:
                best = max(best, previous[i - 1] + 1)
            current[i] = best
        previous, current = current, previous
    return previous[-1]


@dataclass(frozen=True)
class Coincidence:
    original: tuple
    unique: tuple
    n: int

    def excess(self, unique=False):
        aligned, *shifted = self.unique if unique else self.original
        return Fraction(4 * aligned - sum(shifted), 4 * self.n)


def score(pred, peaks, shift=0.0):
    windows = (pred + shift)[:, None] + OFFSETS
    at = np.searchsorted(peaks, windows).clip(1, len(peaks) - 1)
    original = (np.minimum(abs(peaks[at] - windows),
                           abs(peaks[at - 1] - windows)) <= WIDTH).sum(axis=0)
    unique = []
    for column in windows.T:
        ordered = np.sort(column)
        # A generous crop preserves every candidate, including window endpoints.
        lo, hi = np.searchsorted(peaks, [ordered[0] - .02, ordered[-1] + .02])
        distinct = distinct_count(ordered, peaks[lo:hi])
        assert distinct == prefix_count(ordered, peaks[lo:hi])
        unique.append(distinct)
    assert all(a >= b for a, b in zip(original, unique))
    return Coincidence(tuple(map(int, original)), tuple(unique), len(pred))


@dataclass(frozen=True)
class Segment:
    track: int
    minute: int
    n: int
    scores: dict
    shifted: dict


def reconstruct(inputs):
    ears, geometry, made = load_fit_model(inputs)
    times, lines = read_observations(inputs, geometry)
    xyz = np.array([values[2:] for values in geometry.values()])
    all_segments, sparse = {}, Counter()
    fitting_windows = 0
    started = monotonic()
    for triple in combinations(RECEIVERS, 3):
        fitted = [RECEIVERS.index(m) for m in triple]
        omitted = [RECEIVERS.index(m) for m in RECEIVERS if m not in triple]
        fit = "".join(triple)
        remaining = [RECEIVERS[i] for i in omitted]
        found = ears.whales([times[m] for m in triple], xyz[fitted],
                            [lines[m] for m in triple])
        if monotonic() - started > 240:
            raise RuntimeError("Inconclusive: one-core reconstruction exceeded four minutes")
        segments = []
        for index, track in enumerate(found):
            path = track["way"]
            t = made(track)
            lo, hi = path["knots"][[0, -1]]
            t = t[(lo <= t) & (t <= hi) & (t >= 0) & (t < 1200)]
            places = ears.at(path, t)
            brackets = (t // 60).astype(int)
            rest = t[:, None] + ears.ways(places, xyz[omitted], ears.Water())[:, :2]
            fitting = t[:, None] + ears.ways(places, xyz[fitted], ears.Water())[:, :3]
            for minute in sorted(set(brackets)):
                same_minute = brackets == minute
                mask = same_minute & ((rest >= 2) & (rest < 1196)).all(axis=1)
                n = int(mask.sum())
                if n < 10:
                    sparse[fit] += 1
                    continue
                predictions = dict(zip(remaining, rest[mask].T))
                predictions.update(zip(triple, fitting[mask].T))
                for m in triple:
                    local = predictions[m][:, None] + geometry[m][1] + OFFSETS
                    assert ((local >= WIDTH) & (local < 1200 - WIDTH)).all()
                    fitting_windows += local.size
                scores = {m: score(predictions[m], times[m]) for m in RECEIVERS}
                shifted = {m: score(predictions[m], times[m], .5) for m in remaining}
                segments.append(Segment(index, int(minute), n, scores, shifted))
        all_segments[fit] = segments
        print(f"fit {fit} tracks={len(found)} eligible={len(segments)}", flush=True)
    assert fitting_windows == 217425
    return all_segments, sparse


def published_rows(text):
    return {row[0]: row[1:] for line in text.splitlines()
            if "/" in (row := line.split() or [""])[0] and len(row) == 9}


def selection(segments, quota, rank):
    return sorted(segments, key=lambda s: (-rank(s), s.track, s.minute))[:quota]


def locations(segments):
    return {(segment.track, segment.minute) for segment in segments}


def evaluate(segments, judge, unique=False):
    return mean(segment.scores[judge].excess(unique) for segment in segments)


def overlap(left, right):
    return len(locations(left) & locations(right))


def original_row(key, segments, sparse, baseline, fourth, shifted, judge):
    base, vote, plus = (evaluate(group, judge) * 100 for group in (baseline, fourth, shifted))
    return list(map(str, (len(segments), sparse[key], len(baseline), overlap(baseline, fourth)))) + [
        f"{float(v):.4f}" for v in (base, vote, plus, vote - base)]


def label(clock):
    return "same" if clock else "cross"


def pp(value):
    return f"{float(value * 100):+.5f}"


def audit(all_segments, sparse, original, support):
    outcomes, removals, charges = {}, defaultdict(list), defaultdict(Counter)
    total = chosen = 0
    report = []
    for fit, segments in all_segments.items():
        omitted = [m for m in RECEIVERS if m not in fit]
        quota = len(segments) // 2
        assert quota
        for selector, judge in (omitted, omitted[::-1]):
            key = f"{fit}/{selector}{judge}"
            clock = (selector in "ABC") == (judge in "ABC")
            count = selection(segments, quota, lambda s: s.n)
            fourth = selection(segments, quota, lambda s: s.scores[selector].excess())
            shifted = selection(segments, quota, lambda s: s.shifted[selector].excess())
            fitted = selection(segments, quota,
                               lambda s: mean(s.scores[m].excess() for m in fit))
            assert original_row(fit, segments, sparse, count, fourth, shifted, judge) == original[key]
            assert original_row(fit, segments, sparse, fitted, fourth, shifted, judge) == support[key]

            one_fourth = selection(segments, quota, lambda s: s.scores[selector].excess(True))
            one_fit = selection(segments, quota,
                                lambda s: mean(s.scores[m].excess(True) for m in fit))
            total += len(segments)
            chosen += quota
            old = [evaluate(group, judge) for group in (count, fourth, fitted)]
            judge_only = [evaluate(group, judge, True) for group in (count, fourth, fitted)]
            new = [evaluate(group, judge, True) for group in (count, one_fourth, one_fit)]
            outcomes[key] = (old, judge_only, new, clock)
            # Direct signed recount from per-segment hit totals and the quota.
            signed = Fraction()
            for segment in segments:
                weight = int(segment in one_fourth) - int(segment in count)
                aligned, *shifted = segment.scores[judge].unique
                signed += weight * Fraction(4 * aligned - sum(shifted), 4 * segment.n * quota)
            assert signed == new[1] - new[0]

            for minute in range(20):
                left = [s for s in count if s.minute != minute]
                right = [s for s in one_fourth if s.minute != minute]
                removals[minute].append(evaluate(right, judge, True) -
                                        evaluate(left, judge, True) if left and right else None)
            for role, channels in (("selector", selector), ("judge", judge), ("fit", fit)):
                for segment in segments:
                    for m in channels:
                        score_row = segment.scores[m]
                        loss = [a - b for a, b in zip(score_row.original, score_row.unique)]
                        counter = charges[(label(clock), role)]
                        counter.update(rows=1, changed=int(score_row.excess() != score_row.excess(True)),
                                       aligned=loss[0], shifted=sum(loss[1:]),
                                       windows=score_row.n)
            report.append(f"{key} {len(segments)} {quota} {overlap(fourth, one_fourth)} "
                          f"{overlap(fitted, one_fit)} {pp(old[1]-old[0])} "
                          f"{pp(judge_only[1]-judge_only[0])} {pp(new[1]-new[0])} {pp(new[1]-new[2])}")

    assert len(outcomes) == 20 and total == 594 and chosen == 294
    print("Published replay matches both baselines for all 20 rotations")
    print("eligible=594 sparse=50 kept=294 declined=300")
    print("rotation eligible kept fourth-overlap fit-overlap original-gain judge-only-gain "
          "unique-gain unique-fourth-vs-fit")
    print("\n".join(report))

    for name, rows in [
        ("all", list(outcomes.values())),
        *((m, [v for k, v in outcomes.items() if k[-1] == m]) for m in RECEIVERS),
        *((label(clock), [v for v in outcomes.values() if v[3] == clock]) for clock in (True, False)),
    ]:
        for method, values in zip(("original", "judge-only", "unique"), zip(*[r[:3] for r in rows])):
            count_mean, fourth_mean, fit_mean = map(mean, zip(*values))
            print(name, method, *(pp(value) for value in
                  (count_mean, fourth_mean, fit_mean, fourth_mean - count_mean, fourth_mean - fit_mean)))

    for (clock, role), counts in sorted(charges.items()):
        print(clock, role, *(counts[key] for key in ("rows", "changed", "aligned", "shifted", "windows")))
    drops = [(minute, mean(v)) for minute, v in removals.items() if None not in v]
    print("omissions", " ".join(f"{m}:{pp(v)}" for m, v in drops),
          "unavailable", 20 - len(drops))
    print("Independent prefix matching and signed gain tally agree")


if __name__ == "__main__":
    inputs = {path: read_blob(path) for path in BLOBS}
    tracks, sparse = reconstruct(inputs)
    audit(tracks, sparse, published_rows(inputs["ear-vote/results.txt"]),
          published_rows(inputs["ear-vote/support.txt"]))
