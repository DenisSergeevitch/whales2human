"""Recount with the published split and 300-second read jobs."""
import binascii
from datetime import datetime, timedelta
from pathlib import Path

starts, days, deployments = [set(), set()], [set(), set()], [set(), set()]
counts = [0, 0]
seconds = tails = 0
short = 0
for row in Path(__file__).with_name("headers.tsv").read_text().splitlines():
    name, n, _ = row.split()
    _, site, dep, _, stamp = name[:-5].split("_")
    long = stamp.endswith("Z")
    t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ" if long else "%y%m%d%H%M%S")
    half = binascii.crc32(stamp[:8 if long else 6].encode()) & 1
    starts[half].add(t.date())
    deployments[half].add((site, dep))
    counts[half] += 1
    duration = int(n) / 48000
    assert duration >= 5400
    jobs = list(range(3600, 5400, 300))
    if half:
        jobs = range(0, int(duration) + 1, 300)
    elif counts[0] <= 4:
        jobs.append(600)
    for offset in jobs:
        length = min(300, duration - offset)
        if length < 1:
            tails += length
            short += int(length > 0)
            continue
        if half:
            seconds += length
        for point in (offset, offset + length - 0.00001):
            days[half].add((t + timedelta(seconds=point)).date())
for groups in (starts, days, deployments):
    print(len(groups[0]), len(groups[1]), len(groups[0] & groups[1]))
print(counts, seconds / 3600, short, tails)
