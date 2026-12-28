"""Recount nominal forecasts from short lists. Verify both histories without optimization."""

import csv
import runpy
import sys
from fractions import Fraction
from itertools import pairwise
from math import dist
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Share only the primitive input reader. No forecast, geometry or graph code.
streams, _, tracks = runpy.run_path(str(HERE / "score.py"))["inputs"](Path(sys.argv[1]))
slots = [
    (float(row["t_s"]), abs(float(row["range_a_m"]) - float(row["range_b_m"])))
    for row in csv.DictReader(
        (HERE.parent / "click-imprint/transmission_slots.csv").read_text().splitlines()
    )
]
continuations = {
    "b29",
    "a17",
    "b39",
    "a23",
    "a26",
    "b44",
    "a27",
    "b45",
    "a28",
    "b46",
    "a54",
}
common = {
    "a64",
    "a67",
    "b98",
    "a145",
    "a168",
    "a170",
    "a182",
    "a184",
    "a186",
    "a188",
    "a202",
    "a204",
}
series = {k: [round(x, 6) for x in v] for k, v in streams.items()}
names = {
    (s, t): s + str(i)
    for s in "ab"
    for i, t in reversed(list(enumerate(series[s, "SC"], 1)))
}


def point(s, t):
    xs, zs = tracks[s]
    k = int((t * 1e6 - xs[0]) // 60e6)
    f = (t * 1e6 - xs[k]) / 60e6
    assert 0 <= f <= 1 and xs[k + 1] - xs[k] == 60e6
    x = max([300] + [r - 2 * abs(t - u) for u, r in slots]) if s == "b" else 0
    return x, (1 - f) * zs[k] + f * zs[k + 1]


def verify(swaps):
    source = {
        k: ("b" if k[0] == "a" else "a") if name in swaps else k[0]
        for k, name in names.items()
        if 4346 <= k[1] < 79299.5
    }
    assert len(source) == 355 and swaps <= {names[k] for k in source}

    for s in "ab":
        times = []
        for (rec, r), owner in source.items():
            if s != owner:
                continue
            lo, hi = r - 5, r
            receiver = point(rec, r)
            for _ in range(40):
                mid = (lo + hi) / 2
                if dist(point(s, mid), receiver) > 1500 * (r - mid):
                    hi = mid
                else:
                    lo = mid
            assert abs(dist(point(s, lo), receiver) - 1500 * (r - lo)) < 1e-6
            times.append(lo)
        smallest = min(y - x for x, y in pairwise(sorted(times)))
        assert round(smallest, 9) >= 2.2
        print(s, len(times), "minimum gap", round(smallest, 6))

    return source


print("fewest changes", len(common))
listed = verify(common)
print("same keep cue", len(common | continuations))
source = verify(common | continuations)
cases = hits = uses = 0
raw = retained = Fraction()
for a, b in ("ab", "ba"):
    for m in range(4410, 79231, 60):
        local = {k: [x for x in v if m - 64 <= x < m + 68] for k, v in series.items()}
        A, B = local[a, "SC"], local[b, "SC"]
        if not A:
            continue
        records = []
        for t in range(m, m + 60, 2):
            if any(t - 14 <= x < t for x in B) or any(t - 2 <= x < t for x in A):
                continue
            key = (
                min(2, sum(t - 64 <= x < t - 4 for x in A)),
                any(t - 64 <= x < t - 14 for x in B),
                *(
                    any(t - 60 <= x < t for x in seq)
                    for (_, code), seq in local.items()
                    if code != "SC"
                ),
            )
            cue = max((x for x in A if t - 4 <= x < t - 2), default=None)
            target = min((x for x in B if t <= x < t + 10), default=None)
            records.append((t, key, cue, target))
        for t, key, cue, target in records:
            if cue is None:
                continue
            matches = [
                z
                for u, h, c, z in records
                if c is None and h == key and abs(t - u) >= 10
            ]
            if not matches:
                continue
            cases += 1
            uses += len(matches)
            assert all(listed[b, x] == b for x in matches if x is not None)
            raw += Fraction(sum(x is not None for x in matches), len(matches))
            retained += Fraction(
                sum(x is not None and source[b, x] == b for x in matches), len(matches)
            )
            if target is not None:
                assert listed[a, cue] == a and listed[b, target] == b
                assert source[a, cue] == source[b, target] == "b"
                hits += 1
                print(
                    "issue",
                    t,
                    names[a, cue],
                    names[b, target],
                    "controls",
                    len(matches),
                )
assert (cases, hits, uses, retained) == (86, 8, 775, 1)
print(
    "matched, hits, uses, control %, same-b control %",
    cases,
    hits,
    uses,
    round(float(100 * raw / cases), 5),
    round(float(100 * retained / cases), 5),
)
