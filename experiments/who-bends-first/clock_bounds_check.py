"""Independently intersect admissible clock intervals for the T-1428 support."""
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock_bounds import envelope, parse

TABLE_HASH = "7a4e130d016edc4d53db522ae11ea9b70c35d5c4ff822539f76a9f427b9d408f"


def offsets(event, sign, pad):
    """Each inequality gives a possible corrected signed gap for one state."""
    center = sign * event.gap
    close = {1: [(-300, 300, 1, 1)], 0: [(-float("inf"), -300, 0, 0), (300, float("inf"), 0, 0)]}
    before = {
        1: [(-event.b - pad, event.a + pad, 0, 0)],
        0: [(-float("inf"), -event.b + pad, 0, 1), (event.a - pad, float("inf"), 1, 0)],
    }
    for i, j in product(range(2), repeat=2):
        for c, b in product(close[i], before[j]):
            lo, open_lo = max((c[0], not c[2]), (b[0], not b[2]))
            hi, closed_hi = min((c[1], c[3]), (b[1], b[3]))
            if lo < hi or (lo == hi and not open_lo and closed_hi):
                yield i, j, ((lo - center - pad, open_lo), (hi - center + pad, closed_hi))


def feasibility(events, first, pad, limits):
    totals, rows = set(), [set() for _ in events]
    for earlier in combinations(range(len(events)), first):
        candidates = [list(offsets(e, 1 if j in earlier else -1, pad)) for j, e in enumerate(events)]
        for states in product(*candidates):
            lo, is_open = max([(limits[0], False)] + [region[0] for _, _, region in states])
            hi, is_closed = min([(limits[1], True)] + [region[1] for _, _, region in states])
            if lo < hi or (lo == hi and not is_open and is_closed):
                totals.add((sum(x for x, _, _ in states), sum(y for _, y, _ in states)))
                for seen, (x, y, _) in zip(rows, states):
                    seen.add((x, y))
    return totals, rows


def source_check():
    table = Path(__file__).with_name("departures-061.csv")
    if sha256(table.read_bytes()).hexdigest() != TABLE_HASH:
        raise ValueError("061 sample table checksum mismatch")
    tags = {}
    with table.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            values = tuple(Fraction(row[k]) for k in ("tag_seconds", "seconds_from_gone", "depth_m", "pitch_deg"))
            tags.setdefault((int(row["departure"]), row["tag"]), []).append(values)
    bends = {}
    for key, values in tags.items():
        level = median(pitch for _, t, depth, pitch in values if -120 <= t <= -20 and depth < 2)
        fine = [row for row in values if row[1] >= -20]
        zero = next(i for i, row in enumerate(fine) if row[1] == 0)
        for i in range(zero - 1, 4, -1):
            smooth = sum(row[3] for row in fine[i - 5:i + 5]) / 10
            if smooth > level - 10:
                bends[key] = fine[i][0] + (Fraction("3833.84") if key[1] == "061c" else 0)
                break
        else:
            raise ValueError(f"No 061 bend in the sampled window: {key}")
    order = []
    for i in range(1, 4):
        gap = bends[i, "061c"] - bends[i, "061b"]
        order.append(1 if gap > 0 else -1 if gap < 0 else 0)
        print(f"061 row {i}: {'061b' if gap > 0 else '061c' if gap < 0 else 'tie'} first, signed gap {float(gap):+.2f} s")
    _, events, first = next(group for group in parse() if group[0] == "15_061")
    assert order.count(1) == first and 0 not in order
    for pad in (0, 5):
        restricted, restricted_rows = envelope(events, first, pad, known_order=tuple(order))
        full, full_rows = envelope(events, first, pad)
        assert set(restricted) == set(full) and restricted_rows == full_rows
    print("Post-score restriction to the 061 table order leaves both supports and all row states unchanged.")


def main():
    count = 0
    for _, events, first in parse():
        for pad in (0, 5):
            for limits in [(-100, 100)] + [(n, n) for n in (0, -200, -100, 100, 200)]:
                reached, rows = envelope(events, first, pad, limits)
                assert (set(reached), rows) == feasibility(events, first, pad, limits)
                count += 1
    print(f"Independent interval intersection agrees on {count} deployment supports and their row states.")
    source_check()


if __name__ == "__main__":
    main()
