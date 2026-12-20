"""Audit T-119 clock origins against the St Andrews minute archive (S148M).

Both releases describe the same animals. Agreement of one-minute counts
can check a time convention but cannot establish precise synchronization.
"""
import argparse
import csv
import hashlib
import io
import zipfile
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import rdata

BUZZ = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
MINUTE = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
# Teloni et al. Table 1 and Lam et al. Table 3.7, as printed.
ATTACHED = {
    "sw05_199a": "2005-07-18 13:05:47", "sw05_199b": "2005-07-18 14:43:15",
    "sw05_199c": "2005-07-18 16:57:12", "sw17_182a": "2017-07-01 17:00:35",
    "sw17_182b": "2017-07-01 17:17:16", "sw17_186a": "2017-07-05 17:03:51",
    "sw17_186b": "2017-07-05 23:08:53",
}


def ms(seconds):
    return round(1000 * float(seconds))


def compare(elapsed, bins, origin):
    # All annotated starts, including those outside the model's sample.
    times = sorted(origin + t for t in elapsed)
    matched = covered = 0
    for start, n in bins:
        count = bisect_left(times, start + 60000) - bisect_left(times, start)
        covered += count
        matched += min(count, n)
    return f"{matched}/{covered}"


def audit(buzz, minute):
    for path, digest in [(buzz, BUZZ), (minute, MINUTE)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected release of {path.name}")
    elapsed = defaultdict(list)
    with zipfile.ZipFile(buzz) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f, newline="")):
            if row["ind"] in ATTACHED:
                elapsed[row["ind"]].append(ms(row["sfromtot"]))

    # Keep POSIXct as seconds since the Unix epoch. Parse data without running R.
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    mtab = rdata.read_rda(minute, constructor_dict=classes)["mtab"]
    print("tag origin_UTC offset_s known_minutes nBUZZ starts recording attachment")
    for tag, stamp in ATTACHED.items():
        rows = mtab.loc[mtab.Tag_ID == tag].sort_values("Start_UTC")
        origins = {ms(r.Start_UTC) - ms(r.sfromtot) for r in rows.itertuples()}
        if len(origins) != 1 or not rows.Start_UTC.diff().dropna().eq(60).all():
            raise ValueError(f"Check minute spacing or origin for {tag}")
        origin = origins.pop()
        attached = ms(datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc).timestamp())
        known = rows.dropna(subset=["nBUZZ"])
        if not (known.nBUZZ.ge(0) & known.nBUZZ.mod(1).eq(0)).all():
            raise ValueError(f"Check nBUZZ for {tag}")
        bins = [(ms(r.Start_UTC), int(r.nBUZZ)) for r in known.itertuples()]
        starts = elapsed[tag]
        print(tag, datetime.fromtimestamp(origin / 1000, timezone.utc).isoformat(),
              (origin - attached) / 1000, f"{len(bins)}/{len(rows)}", int(known.nBUZZ.sum()),
              len(starts), compare(starts, bins, origin), compare(starts, bins, attached))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("minute", type=Path)
    args = parser.parse_args()
    audit(args.buzz, args.minute)
