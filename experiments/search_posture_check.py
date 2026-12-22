import sys
from itertools import permutations
from pathlib import Path

import numpy as np
import pyreadr

data = pyreadr.read_r(sys.argv[1], use_objects=["mtab"])["mtab"]
observed = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("case "):
        _, delay, pair, a, b, seconds, angle, base, plus, change = line.split()
        key = int(delay), pair, int(a), int(b)
        assert key not in observed
        observed[key] = float(seconds), float(angle)
        assert np.isclose((float(base)-float(angle))**2 - (float(plus)-float(angle))**2,
                          float(change), atol=1e-12, rtol=0)

expected = {}
for prefix, names in [("sw05_199", "abc"), ("sw17_182", "ab"), ("sw17_186", "ab")]:
    for source, receiver in permutations(names, 2):
        a = data[data.Tag_ID == prefix + source]
        b = data[data.Tag_ID == prefix + receiver]

        def complete(rows, length):
            cols = ["fl_rate", "depth_first", "pitch_mean", "RC_prop", "nBUZZ"]
            valid = rows.Session.eq("Baseline") & rows[cols].notna().all(axis=1)
            deep = rows.depth_first.ge(100)
            return deep & valid.rolling(length).sum().eq(length)

        donors = a[complete(a, 4)]
        targets = b[complete(b, 3).shift(fill_value=False) & b.Session.eq("Baseline")
                    & b.pitch_mean.notna()]
        times = targets.Start_UTC.to_numpy()[:, None] - donors.Start_UTC.to_numpy()
        age = times / np.timedelta64(1, "s")
        for offset in (0, 1):
            start = 90 + 60 * offset
            for j, i in zip(*np.where((age >= start) & (age < start + 60))):
                link = offset, prefix + source + receiver, donors.index[i]+1, targets.index[j]+1
                expected[link] = donors.RC_prop.iloc[i], abs(targets.pitch_mean.iloc[j])
assert expected == observed
for offset in (0, 1):
    links = [k for k in expected if k[0] == offset]
    print(offset, len(links), "matches", len({k[2] for k in links}), "A minutes",
          len({k[3] for k in links}), "B minutes")
