"""Count bottom returns carried over from earlier clicks in the pinned archive."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import loadmat


PINS = (
    ("data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    ("dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    ("echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
)
FIELDS = (
    "dive", "click", "late", "opening_outside", "previous_mark", "strict_hits",
    "guard_edge_hits", "conflicting_hits", "permissive", "witness", "candidates",
)
PANELS = ("late", "all", "non-late", "fill")
DRAWS = 1999


@dataclass(frozen=True)
class Mark:
    click: int
    echo_click: int
    outgoing: float
    delay: float
    cell: int
    row: int

    @property
    def arrival(self):
        return self.outgoing + self.delay

    @property
    def locator(self):
        return f"{self.click + 1}:{self.cell}:{self.row}"


def archive(root):
    arrays = []
    for stem, var, digest in PINS:
        file = root / f"sw17_196a_{stem}.mat"
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {file.name}")
        arrays.append(loadmat(file, variable_names=[var])[var].ravel())
    if [len(array) for array in arrays] != [27, 27, 27]:
        raise ValueError("Expected 27 dives in each archive view")
    return zip(*arrays)


def unique_click(times, outgoing):
    left, right = np.searchsorted(times, [outgoing - .001000001, outgoing + .001000001])
    choices = np.flatnonzero(np.abs(times[left:right] - outgoing) <= .001)
    return left + int(choices[0]) if len(choices) == 1 else None


def collect(whale, dive, echo, number, counts):
    if (
        whale["dive_no"].item() != number
        or echo["dive_no"].item() != number
        or not np.array_equal(whale["dive_oldno"], echo["dive_oldno"])
        or dive["name"].item() != "sw17_196a"
    ):
        raise ValueError(f"Record mismatch at dive {number}")
    times, echo_times = (np.sort(a[np.isfinite(a)]) for a in (whale["CLclean"], echo["CLclean"]))
    if not len(times) or not len(echo_times):
        counts["missing_list"] += 1
        return
    if any(np.any(np.diff(clock) <= 0) for clock in (times, echo_times)):
        counts["repeated_click"] += 1
        return
    tracks = echo["bottom"]
    if tracks.dtype.kind != "O":
        if tracks.size and not np.isnan(tracks).all():
            raise ValueError(f"Unexpected numeric bottom field at dive {number}")
        counts["missing_bottom"] += 1
        return

    links = defaultdict(dict)
    for cell, track in enumerate(tracks.ravel(), 1):
        if not track.size:
            continue
        if track.ndim != 2 or track.shape[1] < 2:
            raise ValueError(f"Unexpected bottom shape at dive {number}, cell {cell}")
        for row, (outgoing, delay) in enumerate(track[:, :2], 1):
            counts["knots"] += 1
            if not (np.isfinite(outgoing) and np.isfinite(delay) and delay > 0):
                counts["invalid_knot"] += 1
                continue
            click, other = unique_click(times, outgoing), unique_click(echo_times, outgoing)
            if click is None or other is None or abs(times[click] - echo_times[other]) > .001:
                counts["unlinked_knot"] += 1
                continue
            key = (outgoing, delay)
            if key in links[click]:
                counts["duplicate_knot"] += 1
                continue
            links[click][key] = Mark(click, other, outgoing, delay, cell, row)

    start, end = dive["dive_start"].item(), dive["dive_end"].item()
    low, high = start + 30, end - 30
    pool, conflicts, anchors = [], [], []
    for click, marks in sorted(links.items()):
        if len(marks) != 1:
            counts["conflicting_click"] += 1
            counts["conflicting_knots"] += len(marks)
            conflicts.extend(
                mark for mark in marks.values()
                if low <= times[click] < high and low <= echo_times[mark.echo_click] < high
            )
            continue
        mark = next(iter(marks.values()))
        other = mark.echo_click
        if low <= times[click] < high and low <= echo_times[other] < high:
            pool.append(mark)
        if not (0 < click < len(times) - 1 and 0 < other < len(echo_times) - 1):
            counts["missing_neighbors"] += 1
            continue
        focal = times[click - 1:click + 2]
        alternate = echo_times[other - 1:other + 2]
        if np.any(np.abs(focal - alternate) > .001):
            counts["neighbor_disagreement"] += 1
            continue
        if not (low <= min(focal[0], alternate[0], mark.arrival)
                and max(focal[-1], alternate[-1], mark.arrival) < high):
            counts["boundary"] += 1
            continue
        if not np.all((.2 <= np.diff(focal)) & (np.diff(focal) <= 2.5)):
            counts["pace"] += 1
            continue
        anchors.append(mark)
    return times, start, links, pool, conflicts, anchors


def destination(times, sources, arrivals, guard):
    """Return the containing gap's opening index or -1 for excluded arrivals."""
    gap = np.searchsorted(times, arrivals, side="right") - 1
    safe_gap = np.clip(gap, 0, len(times) - 2)
    valid = (
        (gap > sources) & (gap < len(times) - 1)
        & (arrivals > times[safe_gap] + guard)
        & (arrivals < times[safe_gap + 1] - guard)
    )
    return np.where(valid, gap, -1)


def vector(marks, field, dtype=float):
    return np.array([getattr(mark, field) for mark in marks], dtype=dtype)


def describe_dive(data, number, cases):
    times, start, links, pool, conflicts, anchors = data
    if not anchors:
        # The pool still belongs to the rotation schedule.
        mask = np.empty((0, len(PANELS)), dtype=bool)
    else:
        click = vector(anchors, "click", int)
        low = times[click]
        high = times[click + 1]
        opening = vector(anchors, "arrival")
        late = opening - high > .010
        opening_outside = ~((opening > low + .010) & (opening < high - .010))
        mask = np.column_stack((late, np.ones(len(click), bool), ~late, opening_outside))
    by_gap = [defaultdict(list) for _ in range(3)]
    for pool_or_conflicts, guard, index in ((pool, .010, 0), (pool, 0., 1), (conflicts, 0., 2)):
        gaps = destination(
            times, vector(pool_or_conflicts, "click", int), vector(pool_or_conflicts, "arrival"), guard
        )
        for mark, gap in zip(pool_or_conflicts, gaps):
            if gap >= 0:
                by_gap[index][gap].append(mark)
    hits = np.zeros(len(anchors), dtype=bool)
    permissive = np.zeros(len(anchors), dtype=bool)
    previous_classes = Counter()
    for index, anchor in enumerate(anchors):
        gap = anchor.click
        strict, open_gap, conflicting = (items[gap] for items in by_gap)
        candidates = sorted(strict, key=lambda item: (item.arrival, item.click, item.cell, item.row))
        previous = ("missing", "unique", "conflicting")[min(2, len(links.get(gap - 1, ())))]
        previous_classes[(bool(mask[index, 0]), previous)] += 1
        hits[index] = bool(candidates)
        permissive[index] = bool(open_gap or conflicting)
        cases.append((
            number, gap + 1, int(mask[index, 0]), int(mask[index, 3]), previous,
            len(candidates), len(open_gap) - len(strict), len(conflicting), int(permissive[index]),
            candidates[0].locator if candidates else "",
            ";".join(mark.locator for mark in candidates),
        ))
    indices = vector(pool, "click", int)
    delay = vector(pool, "delay")
    outgoing = vector(pool, "outgoing")
    bins = np.floor((times[indices] - start) / 120).astype(int)
    groups = list(np.split(np.arange(len(pool)), np.flatnonzero(np.diff(bins)) + 1)) if pool else []
    return (
        mask, hits, permissive, previous_classes, groups, delay, outgoing, indices,
        times, vector(anchors, "click", int),
    )


def hit_counts(mask, hits):
    return np.count_nonzero(mask & hits[:, None], axis=0)


def rotate(dive_results):
    rng = np.random.Generator(np.random.PCG64(1793))
    counts = np.zeros((DRAWS, 27, len(PANELS)), dtype=np.int32)
    changed = np.zeros(DRAWS, dtype=int)
    for draw in range(DRAWS):
        for index, data in dive_results.items():
            mask, _, _, _, groups, delay, outgoing, indices, times, anchors = data
            rotated = delay.copy()
            for group in groups:
                rotated[group] = np.roll(delay[group], rng.integers(len(group)))
            changed[draw] += np.count_nonzero(rotated != delay)
            if len(anchors):
                gaps = destination(times, indices, outgoing + rotated, .010)
                available = np.zeros(len(times), dtype=bool)
                available[gaps[gaps >= 0]] = True
                counts[draw, index, :] = hit_counts(mask, available[anchors])
    return counts, changed


def run(root, cases_path):
    cases, exclusions, dives = [], Counter(), {}
    for index, records in enumerate(archive(root)):
        data = collect(*records, index + 1, exclusions)
        if data is not None:
            dives[index] = describe_dive(data, index + 1, cases)
    offered = np.zeros((27, len(PANELS)), dtype=int)
    observed, liberal = offered.copy(), offered.copy()
    previous = Counter()
    for index, (mask, hit, permissive, classes, *_) in dives.items():
        offered[index] = mask.sum(axis=0)
        observed[index] = hit_counts(mask, hit)
        liberal[index] = hit_counts(mask, permissive)
        previous.update(classes)
    if tuple(offered.sum(axis=0)[:2]) != (197, 4523):
        raise ValueError(f"Published panel mismatch: {offered.sum(axis=0)[:2].tolist()}")
    if cases_path:
        with cases_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter="\t", lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows(cases)

    draws, changed = rotate(dives)
    totals = draws.sum(axis=1)
    obs = observed.sum(axis=0)
    lib = liberal.sum(axis=0)
    n = offered.sum(axis=0)
    print("Exclusions and raw knot counts:", dict(sorted(exclusions.items())))
    print("Distinct late windows dives:", np.count_nonzero(offered[:, 0]))
    print("Previous click coverage [unique, conflicting, missing]:", {
        panel: [sum(previous[late, item] for late in flags) for item in ("unique", "conflicting", "missing")]
        for panel, flags in (("late", [True]), ("non-late", [False]), ("all", [True, False]))
    })
    group_sizes = [len(group) for data in dives.values() for group in data[4]]
    print("Rotation cells, non-singleton cells, pool marks, median changed marks:",
          len(group_sizes), sum(size > 1 for size in group_sizes), sum(group_sizes), np.median(changed))
    print("Guard-edge windows, conflict windows, permissive-only late and all:",
          sum(row[6] > 0 for row in cases), sum(row[7] > 0 for row in cases), *(lib - obs)[:2])
    for col, panel in enumerate(PANELS):
        q025, median, q95, q975 = np.quantile(totals[:, col], [.025, .5, .95, .975])
        p = (1 + np.count_nonzero(totals[:, col] >= obs[col])) / (DRAWS + 1)
        print(f"{panel}: {obs[col]}/{n[col]} permissive={lib[col]} median={median:g} "
              f"interval=[{q025:g},{q975:g}] q95={q95:g} upper_tail={p:.4f}")
    print("Fill denominator all:", n[3], "/", n[1], "opening-outside windows")
    print("dive late-hits late-windows all-hits all-windows late-permissive deletion-difference-pp")
    for i, denom in enumerate(offered[:, 0]):
        if denom:
            left = n[0] - denom
            diff = 100 * (obs[0] - observed[i, 0] - np.median(totals[:, 0] - draws[:, i, 0])) / left
            print(i + 1, observed[i, 0], denom, observed[i, 1], offered[i, 1], liberal[i, 0], f"{diff:.6f}")
    print("Control SHA-256:", sha256(draws.astype("<i4", copy=False).tobytes()).hexdigest())
    print("Private cases SHA-256:", case_digest(cases))


def case_digest(cases):
    lines = ["\t".join(FIELDS)] + ["\t".join(map(str, row)) for row in cases]
    return sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="write private TSV")
    args = parser.parse_args()
    run(args.input_dir, args.cases)
