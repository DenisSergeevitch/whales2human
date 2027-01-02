"""Reproduce the archived hit and contested-peak tables with the frozen replay and no new inputs."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import importlib.util
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("frozen_peak_budget", HERE / "check.py")
frozen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = frozen
spec.loader.exec_module(frozen)


def csv_text(header, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()


def contested(predictions, public_peaks, shift):
    """Return all edges of components with more hit predictions than matches."""
    values = [t for _, t in public_peaks]
    edges, neighbors = {}, defaultdict(set)
    for ordinal, predicted in enumerate(predictions, 1):
        target = float(predicted) + shift
        start = bisect_left(values, target - .02)
        stop = bisect_right(values, target + .02)
        candidates = {row for row, time in public_peaks[start:stop]
                      if abs(time - target) <= frozen.WIDTH}
        if candidates:
            edges[ordinal] = candidates
            for row in candidates:
                neighbors[row].add(ordinal)
    assigned = {}
    used_through = 0
    for ordinal, candidates in edges.items():
        usable = [row for row in candidates if row > used_through]
        if usable:
            used_through = min(usable)
            assigned[ordinal] = used_through
    seen = set()
    for ordinal in edges:
        if ordinal in seen:
            continue
        component, frontier = set(), {ordinal}
        while frontier:
            component.update(frontier)
            frontier = {other for emission in frontier for row in edges[emission]
                        for other in neighbors[row]} - component
        seen.update(component)
        if any(emission not in assigned for emission in component):
            for emission in sorted(component):
                for row in sorted(edges[emission]):
                    yield emission, row, int(assigned.get(emission) == row)


def generate():
    inputs = {path: frozen.read_blob(path) for path in frozen.BLOBS}
    predictions = {}
    score = frozen.score

    def capture(pred, peaks, shift=0.0):
        result = score(pred, peaks, shift)
        if shift == 0.0:
            predictions[id(result)] = pred
        return result

    frozen.score = capture
    try:
        all_segments, sparse = frozen.reconstruct(inputs)
    finally:
        frozen.score = score
    frozen.audit(all_segments, sparse,
                 frozen.published_rows(inputs["ear-vote/results.txt"]),
                 frozen.published_rows(inputs["ear-vote/support.txt"]))
    segments = all_segments["BCE"]
    quota = len(segments) // 2
    former = frozen.selection(segments, quota, lambda s: s.scores["F"].excess())
    latter = frozen.selection(segments, quota, lambda s: s.scores["F"].excess(True))
    traded = frozen.locations(former) ^ frozen.locations(latter)
    assert len(traded) == 2
    peaks = [(i, float(row["s"])) for i, row in enumerate(csv.DictReader(
        inputs["echo-ears/arrivals_several.csv"].splitlines()), 2) if row["microphone"] == "F"]
    hits, edges = [], []
    for fit, fit_segments in all_segments.items():
        for segment in fit_segments:
            counts = []
            for m in frozen.RECEIVERS:
                result = segment.scores[m]
                counts.append("/".join(map(str, (result.original[0], result.unique[0],
                                                    sum(result.original[1:]),
                                                    sum(result.unique[1:])))))
            hits.append((fit, segment.track, segment.minute, segment.n, *counts))
    for segment in segments:
        key = ("BCE", segment.track, segment.minute)
        if key[1:] in traded:
            result = segment.scores["F"]
            for shift, original, unique in zip(frozen.OFFSETS, result.original, result.unique):
                component = list(contested(predictions[id(result)], peaks, int(shift)))
                unmatched = {emission for emission, _, _ in component} - {
                    emission for emission, _, selected in component if selected}
                assert len(unmatched) == original - unique
                edges.extend((*key, "F", int(shift), *edge) for edge in component)
    return {
        "segment-hits.csv": csv_text(
            ("fit", "track", "minute", "emissions", *frozen.RECEIVERS), hits),
        "bce-contested.csv": csv_text(
            ("fit", "track", "minute", "receiver", "shift_s", "emission",
             "peak_csv_line", "assigned"), edges),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the derived tables")
    options = parser.parse_args()
    for name, text in generate().items():
        path = HERE / name
        if options.write:
            path.write_bytes(text.encode())
        else:
            assert path.read_bytes() == text.encode(), name
    print("All segment hits and BCE contested-peak rows reproduced")
