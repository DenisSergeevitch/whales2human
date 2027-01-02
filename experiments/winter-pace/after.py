"""Chosen after the score, no vote. Does the same table, read by the same rule, show the summer difference of T-4060 at all?

  python3 after.py
"""
import numpy as np

import winter as w

in_winter = w.winter
SEASONS = {
    "winter, as scored": in_winter,
    "all other months": lambda t: not in_winter(t),
    "the seasons of T-4060 only": lambda t: (2015, 8, 14) <= (t.year, t.month, t.day) <= (2015, 11, 7)
    or (2016, 5, 19) <= (t.year, t.month, t.day) <= (2016, 11, 14) or (2017, 5, 17) <= (t.year, t.month, t.day) <= (2017, 7, 20),
}
for table, size in (("clean-trains.csv.gz", False), ("clear-trains.csv.gz", False), ("clear-trains.csv.gz", True)):
    print(table, "- spacing held fixed" if size else "")
    got = {}
    for label, season in SEASONS.items():
        w.winter = season
        d = w.load(table)
        day, evening = w.sides(d["solar"])
        # another seed for each season, so that the draws of two seasons are independent
        got[label] = w.contrast(d, size=size, seed=len(got))
        w.say(f"  {label}, {day.sum()} by day, {evening.sum()} in the evening, {d['week'].max() + 1} weeks", got[label])
    a = got["winter, as scored"]
    for label in list(SEASONS)[1:]:
        b = got[label]
        w.say(f"  winter less {label}", (a[0] - b[0], np.percentile(a[2] - b[2], [2.5, 97.5])))
