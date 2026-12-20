"""What paired local recordings can bound without a common clock."""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, read

# Sensitivity scenario, never fitted to the observations.
OWN = 15  # ms, upper bound on emission to own logger
PICK = 3  # ms per mark incl. accumulated timebase and picking error


def main(root):
    raw = read(root, "S19A")
    by_row = {c.row: c for v in raw.values() for c in v}
    with (Path(root) / "S19A/sw103a.csv").open(encoding="utf-8-sig", newline="") as f:
        records = dict(enumerate(csv.DictReader(f), 2))

    def focal(row):
        return int(float(records[row]["Focal"]))

    def ms(t):
        return t / MS

    def fmt(seq):
        return [round(x, 4) for x in seq]

    same = [(2684 + j, 2754 + j) for j in range(16)]
    for a, b in same:
        assert by_row[a].who != by_row[b].who
        assert focal(a) + focal(b) == 1
        assert records[a]["Name"] == "TBB" and records[b]["Name"] == "SAM"
    print("April complementary flags", len(same))
    # The later coda is local on exactly one recorder, selected by published
    # Focal rather than arrival timing. Use that device for BOTH endpoints.
    starts = []
    ends = []
    lower = []
    upper = []
    for i in range(1, 16):
        k = 0 if focal(same[i][0]) else 1
        p = by_row[same[i - 1][k]]
        q = by_row[same[i][k]]
        f = by_row[same[i - 1][1 - k]]
        g = by_row[same[i][1 - k]]
        lag = ms(q.t - p.t)
        gap = ms(q.t - p.end)
        assert min(lag, ms(g.t - f.t)) > 0
        starts.append(lag)
        ends.append(gap)
        if i % 2:
            assert focal(p.row) == 0 and focal(f.row) == 1
            lower.append(lag - OWN - 2 * PICK)
            upper.append(ms(g.t - f.t) + OWN + 2 * PICK)
    print("lag on second source tag, ms", fmt(starts[::2]))
    print(
        "before own delay, pair error budget",
        2 * PICK,
        "break-even local delay",
        fmt(x - 2 * PICK for x in starts[::2]),
    )
    print(
        "emission lag intervals with own at most",
        OWN,
        "and pick at most",
        PICK,
        list(zip(fmt(lower), fmt(upper))),
    )
    print(
        "local no longer than cross, lower bound ms",
        fmt(x - 2 * PICK for x in starts[::2]),
    )
    print("end to other start in pair, ms", fmt(ends[::2]))
    print("end to next start between pairs, ms", fmt(ends[1::2]))
    print("min all 15 onset margins, ms", round(min(starts) - OWN - 2 * PICK, 4))
    print(
        "min all 14 transitions after overlapping opening, previous end to next start, ms",
        round(min(ends[1:]) - OWN - 2 * PICK, 4),
    )
    # On the one March tag, lag D = received focal minus received nonfocal.
    # Emission difference = D + (weak-to-tag minus focal-to-tag transit).
    d = []
    for j in range(69, 83, 2):
        x, y = sorted((j, j + 1), key=focal)
        assert focal(x) == 0 and focal(y) == 1
        d.append(ms(by_row[y].t - by_row[x].t))
    print("March focal minus other", fmt(d))
    print("first two lower if local <= cross", fmt(x - 2 * PICK for x in d[:2]))
    print(
        "first two lower if local <= 15 ms only", fmt(x - OWN - 2 * PICK for x in d[:2])
    )
    print("later five need cross minus own below", fmt(-x - 2 * PICK for x in d[2:]))
    print(
        "earliest possible sign change, effective extra m at assumed 1500 m/s",
        round((-max(d[2:]) - 2 * PICK) * 1.5, 3),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
