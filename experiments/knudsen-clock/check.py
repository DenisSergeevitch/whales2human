"""Check product timestamps only. Never decode navigation or acoustic returns."""
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from math import gcd
from functools import reduce
import sys
import tarfile


def repeated(stamps):
    diff = [b - a for a, b in zip(stamps, stamps[1:])]
    if len(diff) < 10:
        return None
    return sum(all(abs(a-b) <= 50000 for a, b in zip(diff[:10], diff[i:i+10]))
               for i in range(11, len(diff)-9))


def main(bath):
    period = [x * 1000000 for x in range(23)]
    assert repeated(period) == 2
    assert repeated(period[:14] + period[15:]) == 0
    assert repeated(period[:10]) is None
    assert repeated([x*x*1000000 for x in range(22)]) == 0
    with tarfile.open(bath) as archive:
        data = archive.extractfile("AR40/609422/data/AR40_136173_dp.geoCSV").read()
    assert sha256(data).hexdigest() == "22047a25a2aa6acb40088dd64d9ae7064030b90490ad4f0ee11d355ce2a31ab9"
    day = datetime(2019, 10, 28)
    start = datetime(2019, 10, 28, 15, 5, 27)
    end = start + timedelta(seconds=207.996)
    rows = [datetime.fromisoformat(x.split(b",", 1)[0].decode())
            for x in data.splitlines() if x.startswith(b"2019-10-28T")]
    print("all rows on UTC date", len(rows))
    print("nearest before", max(t for t in rows if t < start).time(),
          "after", min(t for t in rows if t >= end).time())
    for shift in [0, -10, 10]:
        for pad in [0, 60]:
            lo = start + timedelta(minutes=shift, seconds=-pad)
            hi = end + timedelta(minutes=shift, seconds=pad)
            us = [int((t-day)/timedelta(microseconds=1)) for t in rows if lo <= t < hi]
            ds = [b-a for a, b in zip(us, us[1:])]
            print("minutes", shift, "pad_s", pad, "rows", len(us), "distinct", len(set(us)),
                  "grid_us", reduce(gcd, ds, 0), "max_gap_us", max(ds, default=None),
                  "repeats", repeated(us))
            print("intervals_us", *ds)
    print("synthetic controls OK")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
