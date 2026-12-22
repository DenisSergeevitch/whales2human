"""Usage: python3 -I experiments/beat_trains.py [--moves N] [--procs N] | --write DATA_DIR

The scored run of beat_pace.py from text alone. beat-pace-trains.txt holds every track that the scorer follows in the three
scored encounters. A line is one track: date, number, first click (10 us), the times to the next clicks (10 us), a bar,
then the first 10-s bin and the direction in each bin (delay between the ends of the array in 0.05 us, - if there is none).

By default this prints the pooled statistics of the real pairs. --moves 999 repeats the whole scored run, with the same
random moves. --write makes the text from the click tables in DATA_DIR/S08K.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_pace as bp

TEXT = Path(__file__).with_name("beat-pace-trains.txt")


def write(data):
    with TEXT.open("w") as out:
        for date in bp.HELD_OUT:
            for x in bp.load(data, date):
                clicks = np.rint(x.t * 1e5).astype(int)
                way = [f"{x.way[b] * 2e4:.0f}" if b in x.way else "-" for b in range(min(x.way), max(x.way) + 1)]
                print(date, x.name, clicks[0], *np.diff(clicks), "|", min(x.way), *way, file=out)


def read():
    days = {date: [] for date in bp.HELD_OUT}
    for line in TEXT.read_text().splitlines():
        clicks, ways = line.split(" | ")
        date, name, *clicks = clicks.split()
        first, *ways = ways.split()
        x = bp.Train.__new__(bp.Train)
        x.name, x.way = int(name), {int(first) + i: int(w) / 2e4 for i, w in enumerate(ways) if w != "-"}
        x.set(np.cumsum(np.array(clicks, int)) / 1e5)
        days[date].append(x)
    return days


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", type=Path, metavar="DATA_DIR")
    ap.add_argument("--moves", type=int)
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.write:
        return write(args.write)
    days = read()
    bp._JOB["encounters"] = encounters = [(x, bp.memory(x)) for x in days.values()]
    print("tracks: " + ", ".join(f"{date} {len(x)}" for date, x in days.items()))
    if args.moves:
        bp.SHIFTS = args.moves
        return bp.score(days, encounters, args.procs)
    skip = [{(A.name, B.name) for A, B in bp.pairs(x, 0) if bp.copy(A, B)} for x in days.values()]
    rows, seen = bp.measure(encounters, [0] * len(encounters), skip=skip)
    print(f"{len(rows[0][0])} pair-minutes, {len(rows[0][1])} pace rows")
    for name, value in zip(bp.NAMES[: bp.DECIDE], seen[0], strict=False):
        print(f"{name}, pooled: {value:+.4f}")


if __name__ == "__main__":
    main()
