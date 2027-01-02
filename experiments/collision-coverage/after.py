"""Post hoc check on the unchanged schedule. See after-plan.md."""
from collections import deque
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cover import source, ticks, SECOND

WIDTH = 15_000  # microseconds


def delayed_veto(arrivals, own):
    """At a+WIDTH, query the open interval (a-WIDTH, a+WIDTH)."""
    past, i = deque(), 0
    for a in arrivals:
        now = a + WIDTH
        while i < len(own) and own[i] < now:
            past.append(own[i])
            i += 1
        while past and past[0] <= now - 2*WIDTH:
            past.popleft()
        yield bool(past)


def split(arrivals, own, eligible):
    assert np.all(np.diff(arrivals) > 0) and np.all(np.diff(own) > 2*WIDTH)
    lo = eligible.searchsorted(arrivals - WIDTH, side="right")
    hi = eligible.searchsorted(arrivals + WIDTH, side="left")
    assert np.all((hi - lo == 0) | (hi - lo == 1))
    near = arrivals[hi > lo]
    delta = near - eligible[lo[hi > lo]]
    # Own clicks in (arrival - WIDTH, arrival] veto a post-click arrival.
    post = own.searchsorted(near, side="right") > own.searchsorted(near - WIDTH, side="right")
    assert np.array_equal(~post, delta < 0)
    veto = np.fromiter(delayed_veto(arrivals, own), dtype=bool)
    assert veto[hi > lo].all()
    return tuple(map(int, ((delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum(),
                           (~post).sum(), veto.sum())))


def main(path):
    toy = np.array([-WIDTH, -1, 0, 1, WIDTH, 500_000])
    assert split(toy, np.array([0, 500_000]), np.array([0])) == (1, 1, 1, 1, 4)
    expected = {}
    for line in (HERE / "output.txt").read_text().splitlines()[1:23]:
        pair, _, _, k, m, *_ = line.split()
        expected[pair] = int(k), int(m)
    rows = {}
    for a, b, dt, sent, listener, anchors in source(path):
        arrivals = ticks(sent) + round(SECOND * dt) + 500_000
        pair = a + ">" + b
        row = split(arrivals, ticks(listener), ticks(anchors))
        assert (sum(row[:3]), row[4]) == expected[pair]
        rows[pair] = row
    assert rows.keys() == expected.keys()
    print("A>B before at after KleftPostOnly MvetoDelayed")
    for pair in sorted(rows):
        print(pair, *rows[pair])
    print("descriptive sums, directions may reuse clicks", *np.sum(list(rows.values()), axis=0))


if __name__ == "__main__":
    main(sys.argv[1])
