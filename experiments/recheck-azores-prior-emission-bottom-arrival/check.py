"""Independent native-row and rotation replay for the bottom-return audit."""

import os

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import sha256
from math import isfinite
from pathlib import Path

import numpy as np
from scipy.io import loadmat


EXPECTED = {
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
}
HEADER = (
    "dive\tclick\tlate\topening_outside\tprevious_mark\tstrict_hits\t"
    "guard_edge_hits\tconflicting_hits\tpermissive\twitness\tcandidates"
)
DRAWS = 1999


def read(directory, name):
    field, expected = EXPECTED[name]
    path = directory / ("sw17_196a_" + name + ".mat")
    with path.open("rb") as stream:
        actual = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            actual.update(block)
    if actual.hexdigest() != expected:
        raise ValueError(f"Bad archive digest for {name}")
    records = loadmat(path, variable_names=[field], struct_as_record=False)[field].flatten()
    if len(records) != 27:
        raise ValueError(f"Bad record count for {name}")
    return records


def find_click(clock, outgoing):
    guess = bisect_left(clock, outgoing)
    hits = []
    cursor = guess - 1
    while cursor >= 0 and outgoing - clock[cursor] <= .001:
        hits.append(cursor)
        cursor -= 1
    cursor = guess
    while cursor < len(clock) and clock[cursor] - outgoing <= .001:
        hits.append(cursor)
        cursor += 1
    return hits[0] if len(hits) == 1 else None


def native_records(data, dive, echo, number):
    if (
        (data.dive_no.item(), echo.dive_no.item(), dive.name.item()) != (number, number, "sw17_196a")
        or data.dive_oldno.shape != echo.dive_oldno.shape
        or data.dive_oldno.tolist() != echo.dive_oldno.tolist()
    ):
        raise ValueError(f"Bad deployment linkage at dive {number}")
    click_times = sorted(float(x) for x in data.CLclean.flat if isfinite(x))
    alternative_times = sorted(float(x) for x in echo.CLclean.flat if isfinite(x))
    if not click_times or not alternative_times:
        return
    if len(set(click_times)) != len(click_times) or len(set(alternative_times)) != len(alternative_times):
        return
    if echo.bottom.dtype.kind != "O":
        if any(not np.isnan(item) for item in echo.bottom.flat):
            raise ValueError(f"Unexpected bottom field in dive {number}")
        return

    by_source = defaultdict(dict)
    for cell, marks in enumerate(echo.bottom.flat, 1):
        if marks.size == 0:
            continue
        if marks.ndim != 2 or marks.shape[1] < 2:
            raise ValueError(f"Unexpected mark shape in dive {number}, cell {cell}")
        for row, values in enumerate(marks, 1):
            start, delay = map(float, values[:2])
            if not (isfinite(start) and isfinite(delay) and delay > 0):
                continue
            focal = find_click(click_times, start)
            alternate = find_click(alternative_times, start)
            if focal is not None and alternate is not None:
                if abs(click_times[focal] - alternative_times[alternate]) <= .001:
                    by_source[focal].setdefault((start, delay), (alternate, cell, row))

    dive_start, dive_end = float(dive.dive_start.item()), float(dive.dive_end.item())
    usable_from, usable_to = dive_start + 30, dive_end - 30
    source_pool = []
    conflicted = []
    windows = []
    bins = defaultdict(list)
    for source, marks in sorted(by_source.items()):
        clique = []
        for (outgoing, delay), (echo_source, cell, row) in marks.items():
            if usable_from <= click_times[source] < usable_to:
                if usable_from <= alternative_times[echo_source] < usable_to:
                    clique.append((source, outgoing, delay, cell, row))
        if len(marks) > 1:
            conflicted.extend(clique)
            continue
        if clique:
            cell_number = int((click_times[source] - dive_start) // 120)
            bins[cell_number].append(len(source_pool))
            source_pool.extend(clique)

        ((outgoing, delay), (echo_source, _, _)), = marks.items()
        if source == 0 or source == len(click_times) - 1:
            continue
        if echo_source == 0 or echo_source == len(alternative_times) - 1:
            continue
        focal_three = click_times[source - 1:source + 2]
        other_three = alternative_times[echo_source - 1:echo_source + 2]
        if any(abs(p - q) > .001 for p, q in zip(focal_three, other_three)):
            continue
        incoming = outgoing + delay
        if not all(usable_from <= t < usable_to for t in [*focal_three, *other_three, incoming]):
            continue
        then, low, high = focal_three
        if .2 <= low - then <= 2.5 and .2 <= high - low <= 2.5:
            late = incoming - high > .010
            outside = not low + .010 < incoming < high - .010
            windows.append((source, low, high, late, outside))
    return windows, source_pool, conflicted, by_source, [bins[key] for key in sorted(bins)]


def present(rows):
    return sorted((outgoing + delay, source, cell, row) for source, outgoing, delay, cell, row in rows)


def locator(row):
    _, source, cell, knot = row
    return f"{source + 1}:{cell}:{knot}"


def compare_cases(number, windows, ranked, conflicts, links, lines):
    flags = []
    normal_times = [row[0] for row in ranked]
    conflicted_times = [row[0] for row in conflicts]
    for click, start, end, late, outside in windows:
        left, right = bisect_right(normal_times, start), bisect_left(normal_times, end)
        old = [item for item in ranked[left:right] if item[1] < click]
        hits = [item for item in old if start + .010 < item[0] < end - .010]
        left = bisect_right(conflicted_times, start)
        right = bisect_left(conflicted_times, end)
        disputed = sum(item[1] < click for item in conflicts[left:right])
        old_prior_count = len(links.get(click - 1, ()))
        previous = "conflicting" if old_prior_count > 1 else "unique" if old_prior_count else "missing"
        lines.append("\t".join(map(str, (
            number, click + 1, int(late), int(outside), previous, len(hits), len(old) - len(hits),
            disputed, int(bool(old or disputed)), locator(hits[0]) if hits else "",
            ";".join(map(locator, hits)),
        ))))
        flags.append((bool(hits), bool(old or disputed)))
    return np.asarray(flags, dtype=bool).reshape(-1, 2)


def setup_control(windows, pool, bins):
    start = np.array([item[1] + .010 for item in windows])
    cutoff = np.array([item[2] - .010 for item in windows])
    anchor = np.array([item[0] for item in windows], dtype=int)
    late = np.array([item[3] for item in windows], dtype=bool)
    outside = np.array([item[4] for item in windows], dtype=bool)
    masks = np.array([late, np.ones(len(windows), dtype=bool), ~late, outside])
    source = np.array([item[0] for item in pool], dtype=int)
    outgoing = np.array([item[1] for item in pool])
    delay = np.array([item[2] for item in pool])
    return start, cutoff, anchor, masks, source, outgoing, delay, bins


def draw_controls(panels):
    generator = np.random.Generator(np.random.PCG64(1793))
    counts = np.zeros((DRAWS, 27, 4), dtype="<i4")
    for draw in counts:
        for i, (start, cutoff, anchor, masks, source, outgoing, delay, bins) in panels.items():
            sample = delay.copy()
            for indices in bins:
                offset = int(generator.integers(0, len(indices)))
                shifted = indices[-offset:] + indices[:-offset] if offset else indices
                sample[indices] = delay[shifted]
            if len(start):
                arrival = outgoing + sample
                next_end = np.searchsorted(cutoff, arrival, side="right")
                censored = np.minimum(next_end, len(start) - 1)
                fits = (next_end < len(start)) & (start[censored] < arrival) & (source < anchor[censored])
                found = np.bincount(next_end[fits], minlength=len(start)) > 0
                draw[i, :] = masks @ found.astype(int)
    return counts


def verify(directory, cases):
    lines = [HEADER]
    bundles = [read(directory, stem) for stem in ("data", "dive", "echo")]
    panels = {}
    observed = np.zeros((27, 4), dtype=int)
    offered, permissive = observed.copy(), observed.copy()
    for i, record in enumerate(zip(*bundles)):
        filled = native_records(*record, i + 1)
        if filled is None:
            continue
        windows, pool, conflicts, links, bins = filled
        flags = compare_cases(i + 1, windows, present(pool), present(conflicts), links, lines)
        panels[i] = setup_control(windows, pool, bins)
        masks = panels[i][3]
        observed[i, :] = masks @ flags[:, 0].astype(int)
        permissive[i, :] = masks @ flags[:, 1].astype(int)
        offered[i, :] = masks.sum(axis=1)
    n = offered.sum(axis=0)
    observed_total = observed.sum(axis=0)
    if tuple(n[:2]) != (197, 4523):
        raise ValueError(f"Chronology mismatch: {n.tolist()}")
    native = ("\n".join(lines) + "\n").encode("utf-8")
    if cases is not None:
        primary = cases.read_bytes().splitlines()
        independent = native.splitlines()
        if len(primary) != len(independent):
            raise ValueError(f"Case row count differs: {len(primary)} vs {len(independent)}")
        for row, (expected, found) in enumerate(zip(primary, independent), 1):
            if expected != found:
                raise ValueError(f"Independent TSV differs at row {row}")
        print("Case rows matched:", len(primary) - 1)
    print("Private cases SHA-256:", sha256(native).hexdigest())
    draws = draw_controls(panels)
    totals = draws.sum(axis=1)
    print("Control SHA-256:", sha256(draws.tobytes()).hexdigest())
    for j, label in enumerate(("late", "all", "non-late", "fill")):
        lo, center, hi = np.percentile(totals[:, j], [2.5, 50, 97.5])
        print(label, f"{observed_total[j]}/{n[j]}", "permissive=", permissive.sum(axis=0)[j],
              "control=", float(center), [float(lo), float(hi)])
    for i, denominator in enumerate(offered[:, 0]):
        if denominator:
            left = n[0] - denominator
            delta = (observed_total[0] - observed[i, 0] - np.median(totals[:, 0] - draws[:, i, 0]))
            print("Late dive", i + 1, observed[i, 0], denominator, f"deletion={100 * delta / left:.6f}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="compare scorer's private TSV row by row")
    arguments = parser.parse_args()
    verify(arguments.input_dir, arguments.cases)
