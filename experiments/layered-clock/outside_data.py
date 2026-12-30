"""Additional side sensors on the rest of the original strict panel."""

from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from slices import centres, SHIFTS, RATE, fetch, digest
from study import load


def requested(rows):
    pulses = set()
    cuts = defaultdict(set)
    for row in rows:
        if not row.strict:
            continue
        for key in centres(row):
            pulses.add(key)
            name, letter, sample = key
            for delta in SHIFTS:
                a = (sample + delta - 4000) // RATE
                b = (sample + delta + 3999) // RATE
                cuts[name, letter].update(range(a, b + 1))
    if (len(pulses), len(cuts), sum(map(len, cuts.values()))) != (1248, 28, 842):
        raise ValueError("Changed panel")
    return cuts


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (4, 5):
        raise SystemExit("outside_data.py PARENT NAVIGATION AUDIO [--fetch]")
    p, n, w = map(Path, sys.argv[1:4])
    if w.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose an external audio folder")
    requests = requested(load(p, n))
    if sys.argv[4:] == ["--fetch"]:
        fetch(requests, w)
    print(*digest(requests, w))
