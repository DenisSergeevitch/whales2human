"""The codas heard at S6 (T-1765): do they reach the canyon array, 10 km away, now that the clocks are tied? After the score, no vote.

    python3 codas.py SHRU...        folders of ../gulf-pace/scan.py"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np

import both

REACH, STEP, FAR = 11.0, 0.02, 800.0                               # s: 10 km of sound and the scatter of the line, one bin, delays that serve as chance

both.setup(sys.argv[1:])
yes = Counter()
for r in csv.DictReader(open(both.HERE.parent / "gulf-codas-second.csv")):
    if r["what"] == "loud" and r["yes"]:
        yes[r["hour"], r["start"], r["clicks"]] += int(r["yes"])
hours = defaultdict(list)
for r in csv.DictReader(open(both.HERE.parent / "gulf-codas.csv")):
    if r["kind"] == "coda" and yes[r["hour"], r["start"], r["clicks"]] >= 2:
        hours[datetime.strptime(r["hour"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)].append(float(r["start"]) + np.r_[0, np.cumsum([float(x) for x in r["gaps_ms"].split()]) / 1000])
print(sum(map(len, hours.values())), "codas accepted by both judges. Clicks of the codas that meet a click at the canyon at one common delay")
x = np.arange(-FAR, FAR + STEP, STEP)
for day, codas in sorted(hours.items()):
    h, c = day.timestamp(), np.concatenate(codas)
    lag = both.SLOPE * (h - both.START) / 86400 + both.OFFSET
    t = both.clicks(h + c.min() - 900, h + c.max() + 900) - h
    if len(t) < 10:
        print(f"{day:%d %B %H:%M}: {len(codas)} codas, no recording or no click at the canyon")
        continue
    n = np.histogram((t[None] - c[:, None]).ravel(), x)[0]
    n, mid = n[:-1] + n[1:], x[1:-1]
    near, w = abs(mid - lag) < REACH, int(2 * REACH / STEP)
    away = [n[k:k + w].max() for k in range(0, len(n) - w, w) if not near[k:k + w].any()]
    print(f"{day:%d %B %H:%M}: {len(codas)} codas, {len(c)} clicks. Within {REACH:.0f} s of the line at most {n[near].max()} meet. Elsewhere, as wide: {np.median(away):.0f} in the middle, 95% up to {np.percentile(away, 95):.0f}")
