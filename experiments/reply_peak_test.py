"""Synthetic test of the T-138 follow-up windows. No recordings needed.

Run: python3 -I experiments/reply_peak_test.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reply_gap_anchor as g  # noqa: E402
import reply_peak as p  # noqa: E402
import reply_peak_check as c  # noqa: E402

M = 1.0  # stands in for the median coda length
g.LO, g.HI = 2.5, 3.5


def close(got, want):
    if want is None or got is None:
        return got is want
    return all(abs(x - y) < 1e-9 for x, y in zip(got, want))


# (coda length, planned start window, start window of the first run), all for a coda starting at 0
CASES = [
    (0.5, (3.5, 4.5), (3.5, 4.5)),   # shorter than the median: the cut never matters
    (1.0, (3.5, 4.5), (3.5, 4.5)),   # at the median: both windows coincide
    (1.8, (3.5, 4.5), (4.3, 4.5)),   # longer: the first run lost 3.5-4.3 s
    (2.2, (3.5, 4.5), None),         # longer by more than 1 s: the first run lost the whole window
    (4.0, (4.0, 4.5), None),         # last click inside the window: cut at the last click
    (5.0, None, None),               # last click after the window: nothing left
]
for dur, planned, first in CASES:
    end, start = p.planned_windows(0.0, dur, M)
    assert close(end, (dur + 2.5, dur + 3.5)), dur
    assert close(start, planned), (dur, start)
    assert close(p.first_run_windows(0.0, dur, M)[1], first), dur

# One recording. Role 1 makes a short coda (10-10.5 s) and a long one (40-41.8 s). Role 2 starts five times.
# Short: end (13, 14], start (13.5, 14.5]. Long: end (44.3, 45.3], start (43.5, 44.5].
ROWS = [(1, 10.0, 10.5), (1, 40.0, 41.8)] + [(2, t, t + 0.1) for t in (13.2, 14.2, 43.7, 44.4, 45.0)]
EXPECT = {False: [3, 3, 2, 2],   # end, start, end-only (13.2, 45.0), start-only (14.2, 43.7)
          True: [3, 2, 2, 1]}    # first run: 43.7 s is lost
key = ("20000101", "synthetic")
data = g.prepare({key: [(i, *r) for i, r in enumerate(ROWS, 2)]}, [])
rows, t0, span = c.usable({"synthetic": ROWS})["synthetic"]
for first_run, want in EXPECT.items():
    g.windows = p.first_run_windows if first_run else p.planned_windows
    whole = g.score(data, M, v2=False)[key[0]]
    parts = g.score(data, M, v2=True)[key[0]]
    obs, exp = c.tally(rows, t0, span, M, 2.5, 3.5, first_run)
    assert [whole[0], whole[2], parts[0], parts[2]] == want, (first_run, whole, parts)
    assert obs == want, (first_run, obs)
    assert all(abs(x - y) < 0.02 for x, y in zip([whole[1], whole[3], parts[1], parts[3]], exp)), (whole, parts, exp)
print("ok: windows for codas shorter and longer than the median, scorer and recount agree")
