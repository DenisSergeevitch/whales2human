"""In which order do the repeated files lie? From the list alone: python3 order.py repeated.csv"""
import csv
import re
import sys
from datetime import datetime


def clock(name):
    return datetime.strptime("".join(re.search(r"_(20\d{6})_(\d{6})Z", name).groups()), "%Y%m%d%H%M%S")


rows = list(csv.DictReader(open(sys.argv[1])))
pairs = sorted((clock(r["same_sound_as"]), clock(r["file"])) for r in rows)        # name of 2020, recording of 2018
steps = [(b[1] - a[1]).total_seconds() / 3600 for a, b in zip(pairs, pairs[1:])]
hour = [-1.5 < s < -0.5 for s in steps]
print(f"{len(pairs)} files in the order of their names of 2020, {len(steps)} steps")
print(f"  back by about one hour {sum(hour)}, further back {sum(s <= -1.5 for s in steps)}, forward {sum(s > 0 for s in steps)}, by up to {max(steps) / 24:.0f} days")
print(f"  {1 + hour.count(False)} stretches that run back hour by hour")
turned = dict(zip([p[0] for p in pairs], sorted((p[1] for p in pairs), reverse=True)))
wrong = sorted(abs((turned[a] - b).total_seconds()) / 86400 for a, b in pairs)
print(f"  whole block turned round: the middle file is off by {wrong[len(wrong) // 2]:.0f} days, the worst by {wrong[-1]:.0f}")
days = sorted({b.date() for _, b in pairs})
print("  first and last day of 2018:", days[0], days[-1], "none between", ", ".join(f"{a} and {b}" for a, b in zip(days, days[1:]) if (b - a).days > 1))
