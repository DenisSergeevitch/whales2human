"""T-101. Validate timing against the separate one-minute archive, no model fit."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import rdata

MINUTES = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
BUZZES = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"

# Attachment times from S95T and S101T, shift from T-148 in seconds.
CLOCKS = {
    "sw05_199a": ("2005-07-18 13:05:47", -7200),
    "sw05_199b": ("2005-07-18 14:43:15", -7200),
    "sw05_199c": ("2005-07-18 16:57:12", -7200),
    "sw17_182a": ("2017-07-01 17:00:35", -282),
    "sw17_182b": ("2017-07-01 17:17:16", 0),
    "sw17_186a": ("2017-07-05 17:03:51", 0),
    "sw17_186b": ("2017-07-05 23:08:53", 5),
}


def compare(starts, counts, shift):
    bins = Counter()
    for start in starts:
        minute = (start-shift)//60_000
        if minute in counts:
            bins[minute] += 1
    return sum((bins & counts).values()), sum(bins.values())


def audit(minutes, archive):
    for path, digest in [(minutes, MINUTES), (archive, BUZZES)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path.name)
    starts = defaultdict(list)
    with zipfile.ZipFile(archive) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f)):
            if row["ind"] in CLOCKS:
                starts[row["ind"]].append(round(1000*float(row["sfromtot"])))
    # rdata returns numeric POSIX seconds for these time columns.
    source = rdata.read_rda(minutes)["mtab"]
    print("tag minutes offset_s btab recorded_hits/covered attachment_hits/covered")
    for tag, (stamp, expected) in CLOCKS.items():
        rows = source[source.Tag_ID == tag].sort_values("sfromtot")
        origin = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc).timestamp()
        first = round(1000*rows.sfromtot.iloc[0])
        counts = Counter()
        for i, r in enumerate(rows.itertuples()):
            assert abs(r.Start_UTC-r.sfromtot-origin-expected) < .00001
            assert round(1000*r.sfromtot) == first+60_000*i
            if math.isfinite(r.nBUZZ):
                counts[i] = int(r.nBUZZ)
        offsets = [t-first for t in starts[tag]]
        print(tag, len(rows), expected, len(offsets), compare(offsets, counts, 0),
              compare(offsets, counts, 1000*expected))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    audit(args.minutes, args.archive)
