"""Second calculation. Usage: check.py S02.csv S782M.csv S01.csv  (standard library)

Zeller's rule gives the weekday, medians replace means, and weeks are turned block by block.
"""
import csv
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(4)


def weekend(y, m, d):
    if m < 3:
        y, m = y - 1, m + 12
    return (d + 13 * (m + 1) // 5 + y % 100 + y % 100 // 4 + y // 100 // 4 + 5 * (y // 100)) % 7  # 0 Saturday, 1 Sunday


for path, sea in zip(sys.argv[1:4], ("Pacific", "Mediterranean", "Dominica")):
    calls, clan = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        if sea == "Pacific":
            if len(r["date"]) != 10:
                continue
            date, key, n, length = tuple(map(int, r["date"].split("-"))), (r["loc"], r["clan_name"]), r["nclicks"], r["duration"]
        elif sea == "Mediterranean":
            date, key, n, length = (int(r["year"]), int(r["month"]), int(r["day"])), (r["loc"], r["dialectname"]), r["nclicks"], r["duration"]
        else:
            d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
            date, key, n, length = (y, m, d), ("DOM", r["Clan"]), r["nClicks"], r["Duration"]
        if float(n) >= 2 and length and float(length) > 0:
            clan[key[1]].append(float(n))
            calls[key[0], date].append((key[1], float(n)))
    middle = {k: st.fmean(v) for k, v in clan.items()}
    value = {k: st.fmean(n / middle[c] for c, n in v) for k, v in calls.items() if sum(3 <= n <= 10 for _, n in v) >= 5}
    blocks = defaultdict(list)
    for (place, date), v in value.items():
        blocks[place, date[0]].append((weekend(*date), v))
    blocks = [[(q, v - st.median(x for _, x in b)) for q, v in b] for b in blocks.values() if len(b) >= 3]

    def gap(turn):
        free, work = [], []
        for b, t in zip(blocks, turn):
            for q, v in b:
                (free if (q + t) % 7 < 2 else work).append(v)
        return st.median(free) - st.median(work)
    real = gap([0] * len(blocks))
    fake = [gap([random.randrange(7) for _ in blocks]) for _ in range(4000)]
    c = st.fmean(fake)
    print(f"{sea:13} clicks at the weekend, difference of medians {100 * real:+.1f}%  p {(1 + sum(abs(f - c) >= abs(real - c) for f in fake)) / 4001:.4f}  dates {sum(map(len, blocks))}")
