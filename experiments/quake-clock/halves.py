"""The reading without a vote: each deployment split into the first and second half of its earthquakes with sound near 0.

  python3 -I halves.py LEVELS
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock

q = clock.quakes()
for device in clock.ASKED + clock.KNOWN:
    station, lat, lon = clock.PLACE[device]
    rows = clock.at_lags(clock.stand_out(clock.levels(sys.argv[1], device)), clock.arrivals(q, lat, lon))
    rows = rows[np.isfinite(rows[:, 715:726]).any(1)]
    half = len(rows) // 2
    for name, part in (("first", rows[:half]), ("second", rows[half:])):
        lag, high, rest, clear = clock.judge(clock.curve(part))
        print(f"station {station}, AMAR{device}, {name:6s} half: {len(part):3d} earthquakes, best at {lag:+4d} min, height {high:4.1f}, best elsewhere {rest:3.1f} -> {clock.answer(lag, clear)}", flush=True)
