"""Latest possible emission. Construct return deadlines from the earlier B prefix alone."""

import csv
import sys
from collections import defaultdict
from math import cos, radians
from pathlib import Path
from statistics import median

import blind
import prior
import tetra
from bearing import C0, C1, EPS, U, V, lower_range
from tally import key, records

K = C0 * (U + V) / (C0 - V)
FS = blind.FS


def deadline(range_floor, issue_gap):
    """Measured return time relative to issue in seconds, assuming emission at or after issue."""
    return (range_floor - K * issue_gap - C1 * EPS) / (C1 + K)


def timing(record, model, b, bands):
    shift = int(record["shift"])
    earlier = model.paths(b[:3], shift)
    assert earlier.strong and len(earlier.routes) == int(record["broad"])
    assert sum(r.strong for r in earlier.routes) == int(record["strong"])
    low = [prior.ranges(bands, t)[0] for t in b[:3]]
    p = median([b[j + 1] - b[j] for j in range(3)]) / FS
    issue_gap = 0.75 * p + 0.05
    closest = [max(model.near(t, shift)[0]) for t in b[:3]]
    new = {field: record[field] for field in ("day", "file", "b", "a", "shift")}
    new["issue_after_b4"] = issue_gap
    new["period"] = p
    for h in (50, 0):

        def floor(i, t, excess=h):
            r = lower_range(low[i], (int(t) - b[i] - shift) / FS, 5)
            return prior.transport(r, (b[-1] - b[i]) / FS, excess)

        options = [sorted(floor(i, t) for i, t in enumerate(r.times)) for r in earlier.routes]
        all_three = min(x[-1] for x in options)
        two = min(x[1] for x in options)
        one = min(floor(i, t) for i, t in enumerate(closest))
        assert all_three >= two >= one
        for name, minimum in zip(("all", "two", "one"), (all_three, two, one)):
            field = f"{name}_{h}"
            new[field] = deadline(minimum, issue_gap)
            # Check the earlier reductions against the already stored phase floors.
            # No angle, cue or response is needed to set a deadline.
            if record["angle"]:
                a = (int(record["a"].split()[-1]) - b[-1]) / FS
                angle = max(0, float(record["angle"]) - (30 if h else 0))
                old = prior.phase_floor(max(0, minimum), a, p, 1 - cos(radians(angle)), h)
                assert abs(old - float(record[field])) < 1e-10
    return new


def run(folder, output, view):
    groups = defaultdict(list)
    for r in records(output / f"prior-{view}.csv"):
        if r["n"] == "3" and int(r["strong"] or 0):
            groups[key(r)].append(r)
    primary = {p.name: p for p, _, _ in tetra.slices(folder, "test", view == "C")}
    companion = {p.name[:-6]: p for p, _, _ in tetra.slices(folder, "test", view == "B")}
    distances = {}
    for line in (prior.HERE / "prior-spacing.txt").read_text().splitlines():
        k, *pairs = line.split()
        distances[k] = [tuple(map(int, p.split("="))) for p in pairs]
    prev = ""
    for (name, b_marks, _), rows in groups.items():
        if prev != name:
            print(name, flush=True)
            prev = name
        k = name[:-6]
        b = tuple(map(int, b_marks.split()))
        bands = distances[k]
        p = median([b[j + 1] - b[j] for j in range(3)])
        end = (4 * b[3] + 3 * p) // 200000 * 50000
        width = max(prior.gate(prior.ranges(bands, t)[1]) for t in b[:3])
        left = blind.source(primary[name])[:, :end]
        right = blind.source(companion[k])[:, :end]
        model = blind.Find(left, right, set(b[:3]), width)
        for r in rows:
            assert width == int(r["gate_ms"]) * 100 and end == int(r["block_end"])
            assert b[0] + int(r["shift"]) - width >= 428
            assert b[2] + max(0, int(r["shift"]) + width + 28) < end - 400
            yield timing(r, model, b, bands)
        model.clear()


if __name__ == "__main__":
    inputs, output, view = Path(sys.argv[1]) / "S09", Path(sys.argv[2]), sys.argv[3]
    rows = list(run(inputs, output, view))
    assert len(rows) == {"B": 388 + 318, "C": 510 + 352}[view]
    with (output / f"deadlines-{view}.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("Prefix deadlines", view, len(rows))
