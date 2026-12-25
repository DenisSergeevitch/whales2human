"""Independent S19A reconstruction of the alert split in #405. Python 3.11+."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CUT = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
       "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
DEV = {"2014106", "2014114", "2014119", "2015061", "2015078", "2015085", "2015090"}
S = 10**9
MS = 10**6


def log(*items):
    print(*items, file=sys.stderr)


class Series(NamedTuple):
    line: int
    uid: int
    role: int
    valid: bool
    t: int
    marks: tuple


def source(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong S19A checksum")
    inventory = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            day = r["Date"][-4:] + tag[:3]
            role = int(r["Whale"])
            ok = r["Focal"] == ("1.0" if role == 1 else "0.0")
            times = [round(Decimal(r["TsTo"]) * S)]
            for k in range(1, min(int(r["nClicks"]), 41)):
                times.append(times[-1] + round(Decimal(r["ICI"+str(k)]) * S))
            item = Series(line, int(r["codaNUM2018"]), role, ok, times[0], tuple(times))
            inventory[day][tag][r["REC"]].append(item)
    for day, tags in sorted(inventory.items()):
        tag = min(tags)
        yield day, tag, tags[tag]


def trials(tag, recs, counts):
    marks = sorted(t for block in recs.values() for c in block for t in c.marks)
    stop = (CUT.get(tag, 10**9) - 30) * S

    def clear(t, gap=2*MS):
        return bisect_right(marks, t+gap) - bisect_left(marks, t-gap) == 1

    for block in recs.values():
        wear = sorted((c for c in block if c.role == 1), key=lambda c: (c.t, c.uid))
        valid = [c for c in wear if c.valid]
        for a in block:
            now = a.t + 10*MS
            if a.role == 1 or not a.valid or now >= stop or not clear(a.t, 10*MS):
                continue
            past = [b for b in valid if b.t < a.t]
            if len(past) < 2:
                continue
            old, last = past[-2:]
            period = last.t - old.t
            if not S <= period <= 8*S or a.t - last.t > 8*S:
                continue
            counts["eligible"] += 1
            d = last.t + period - now
            group = "E" if d < 0 else "U" if d <= S//4 else "L"
            b = next((c for c in wear if c.t > now), None)
            if b is None or b.t > now + 6*S:
                counts["outside"] += 1
                continue
            if not b.valid or b.t >= stop or not clear(b.t):
                counts["unclear"] += 1
                continue
            counts["scored"] += 1
            second = a.marks[1] if len(a.marks) > 1 else None
            early = int(b.t < second) if second and second > now else "NA"
            row = (tag, a.line, old.line, last.line, b.line, d, b.t-now, group, early,
                   int(b.t-now <= S//4), int(any(max(c.marks) >= a.t for c in past)),
                   int(any(now < c.t < b.t for c in block)), int(not (clear(old.t) and clear(last.t))))
            yield now, b.uid, row


def fraction(rows, groups, endpoint):
    flags = [r[endpoint] for r in rows if r[7] in groups and r[endpoint] != "NA"]
    return Fraction(sum(flags), len(flags)) if flags else None


def rate(rows, groups):
    selection = [r for r in rows if r[7] in groups]
    known = [r[8] for r in selection if r[8] != "NA"]
    return f"{groups} {sum(known)}/{len(known)} {sum(r[9] for r in selection)}/{len(selection)}"


def contrasts(rows, dates, title):
    log(title, *(rate(rows, g) for g in ("E", "U", "L", "EU")))
    for endpoint in (8, 9):
        gaps = {}
        for day in sorted(dates):
            same = [r for r in rows if r[0] == day]
            u, e = (fraction(same, g, endpoint) for g in "UE")
            if u is not None and e is not None:
                gaps[day] = u-e
        if not gaps:
            log("No shared dates for endpoint", endpoint)
            continue
        # For each date contrast, fixed group counts give expectation zero.
        # Sign flips are a separate reference over dates, including zero gaps.
        total = sum(gaps.values())
        tail = sum(sum(x*s for x, s in zip(gaps.values(), signs)) >= total
                   for signs in product((-1, 1), repeat=len(gaps)))
        log("second" if endpoint == 8 else "fixed", "mean", float(mean(gaps.values())),
            "tail", f"{tail}/{2**len(gaps)}", "gaps", *[f"{k}:{v}" for k,v in gaps.items()])
        if len(gaps) > 1:
            log("omit", *(f"{k}:{float((total-v)/(len(gaps)-1)):+.8f}" for k,v in gaps.items()))


def main(path):
    dates, unique, counts = {}, {}, Counter()
    for day, tag, recs in source(path):
        dates[tag] = day
        for t, uid, row in trials(tag, recs, counts):
            if uid not in unique or t < unique[uid][0]:
                unique[uid] = t, row
    rows = sorted((r for _, r in unique.values()), key=lambda r: r[1])
    log(counts, "distinct", len(rows))
    for r in rows:
        print(*r, sep="\t")
    if (counts["eligible"], counts["scored"], len(rows),
        rate(rows, "EU").split()[1], rate(rows, "L").split()[1]) != (639, 493, 402, "21/61", "21/341"):
        raise ValueError("Parent counts differ")
    log("Each group reports before-click-two and fixed-250-ms fractions")
    for tag, day in dates.items():
        part = [r for r in rows if r[0] == tag]
        log(datetime.strptime(day, "%Y%j").date(), tag, *(rate(part, g) for g in "EUL"))
    largest = Counter(r[0] for r in rows if r[7] != "L").most_common(1)[0][0]
    contrasts(rows, dates, "all")
    contrasts([r for r in rows if dates[r[0]] in DEV], dates, "development")
    contrasts([r for r in rows if dates[r[0]] not in DEV], dates, "later")
    contrasts([r for r in rows if r[0] != largest], dates, "without "+largest)
    contrasts([r for r in rows if not any(r[10:])], dates, "screened")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
