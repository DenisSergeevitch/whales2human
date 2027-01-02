"""Regression cases for matching the first mark of a pair."""
from collections import Counter
from pathlib import Path
import runpy
import numpy as np

here = Path(__file__).resolve().parent
check = runpy.run_path(str(here/"verify.py"))
b = check["build"]
for first, last, listed, expect in [(5.9, 0, 10.1, 1), (5.9, 0, -7, 0),
                                     (179, -178, -171, 1), (179, -178, -170.9, 0)]:
    # The earlier mark at exactly 100 s in release order is outside the A cone.
    t = np.r_[np.arange(16., 56.), 100., 100., 105.]
    az = np.r_[np.full(40, 90.), -60., first, last]
    low = np.r_[np.zeros(41), .8, .8]
    inputs = t, az, np.full(len(az), 17.), low
    assert b["event"](t, az, low, 42) == 41
    assert (42, 41) in list(check["anchors"](t, np.rint(az*10).astype(int), low, 160))
    pairs = [r for r in b["decisions"](inputs, 160, [(100., listed)], Counter()) if r[4]]
    assert len(pairs) == 1 and pairs[0][5] == expect
    print(first, last, listed, expect)
