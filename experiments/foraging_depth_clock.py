"""T-95. Compare depth on two published time labels for the same tags."""
import argparse
import csv
import hashlib
import math
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

import rdata

STATES = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
MINUTES = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
TABLE = {"sw05_199a": "13:05:47", "sw05_199b": "14:43:15", "sw05_199c": "16:57:12"}


def compare(states, minutes):
    for path, digest in [(states, STATES), (minutes, MINUTES)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path.name)
    m = rdata.read_rda(minutes)["mtab"]
    with states.open(newline="") as stream:
        rows = list(enumerate(csv.DictReader(stream), 2))
    for tag, start in TABLE.items():
        t = datetime.fromisoformat("2005-07-18 "+start).replace(tzinfo=timezone.utc)
        seq = m[m.Tag_ID == tag]
        lookup = {round(r.sfromtot): r for r in seq.itertuples()}
        assert len(lookup) == len(seq)
        shifts = (seq.Start_UTC-seq.sfromtot-t.timestamp()).to_numpy()
        assert max(abs(shifts+7200)) < 1e-5
        selected = [(j, float(r["sfromtot"]), float(r["depth"]))
                    for j, r in rows if r["tagid"] == tag]
        assert len({round(s) for j, s, d in selected}) == len(selected)
        print(tag, "S23 minutes, S148M minutes, shift", len(selected), len(seq), shifts[0])
        tail = seq[seq.sfromtot > max(v[1] for v in selected)+1]
        print("extra later minutes, with buzz counts", len(tail), tail.nBUZZ.count())
        for field in ("depth_first", "depth_mean"):
            errors = []
            for shift in (0, 7200):
                result = {}
                offsets = []
                for j, s, depth in selected:
                    match = lookup.get(round(s)+shift)
                    if match is None:
                        continue
                    offsets.append(abs(s+shift-match.sfromtot))
                    assert offsets[-1] <= 1
                    error = abs(depth-getattr(match, field))
                    if math.isfinite(error):
                        result[j] = error
                errors.append(result)
                print("shift, max time discrepancy", shift, round(max(offsets, default=0), 6))
            common = errors[0].keys() & errors[1].keys()
            print(field, "available", *map(len, errors), "common", len(common))
            for label, series in zip(("elapsed", "Table1"), errors):
                if not common:
                    print(label, "no common minutes")
                    continue
                worst = max(common, key=lambda j: (series[j], -j))
                print(label, "median max row", round(median(series[j] for j in common), 6),
                      round(series[worst], 6), worst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("states", type=Path)
    parser.add_argument("minutes", type=Path)
    args = parser.parse_args()
    compare(args.states, args.minutes)
