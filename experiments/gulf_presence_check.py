"""Recount warnings from bytes by site-day, with an independent tabular fit."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import re
from statistics import mean
from zipfile import ZipFile


def bins(archive):
    headers = re.compile(rb"<(Start|Count|Bin_Effort_sec|AdultFemale_Offspring|Mid-size|Adult_Male)>([^<]+)<")
    with ZipFile(archive) as z:
        for name in z.namelist():
            if not name.endswith(".xml"):
                continue
            days = defaultdict(dict)
            for record in z.read(name).split(b"<Detection>")[1:]:
                v = dict(headers.findall(record))
                time = datetime.fromisoformat(v[b"Start"].decode())
                when = time.hour*12+time.minute//5
                d = days[time.date()]
                assert when not in d
                n = int(v[b"Count"])
                bits = (v.get(b"AdultFemale_Offspring"), v.get(b"Mid-size"), v.get(b"Adult_Male"))
                if v[b"Bin_Effort_sec"] != b"300" or n == 0 or b"NaN" in bits:
                    continue
                assert all(x in (b"1", b"0") for x in bits)
                d[when] = n, int(b"".join(reversed(bits)), 2)
            for day, slots in days.items():
                yield name[:2], day, slots


def group(n):
    return sum(n >= k for k in (50, 150, 300))


def recount(path):
    hits, denom = Counter(), Counter()
    found, totals = {}, Counter()
    for site, day, d in bins(path):
        year = day.year
        phase = year >= 2014
        fired, age = False, 0
        for t in range(288):
            if t not in d or not d[t][1] % 2:
                age, fired = 0, False
                continue
            age += 1
            n, code = d[t]
            if code >= 4:
                totals[phase, "joint"] += 1
                if n < 4:
                    print("insufficient disjoint intervals", site, day, t, n)
            if age < 2 or t+1 not in d or d[t-1][1] >= 4:
                continue
            target = 1-d[t+1][1] % 2
            history = (site, sum(age >= k for k in (3, 6, 12)))
            key = history+(group(n), group(d[t-1][0]), code in {3, 7}, t >= 144)
            if code < 4:
                if not phase:
                    for part in (history, key):
                        for fold in (0, year):
                            hits[part, fold] += target
                            denom[part, fold] += 1
            elif not fired:
                fired = True
                found[site, int(day.strftime("%Y%m%d")), t] = (
                    key, (d[t-1][1], code, d[t+1][1], d[t-1][0], n, age, target))
            else:
                continue
            totals[phase, "decisions"] += 1
            totals[phase, "breaks"] += target
    print("primary", sorted(totals.items()))
    return hits, denom, found


def check(stats, log, later):
    hits, denom, found = stats
    ref = {}
    for line in log.read_text().splitlines():
        if line.startswith("trial "):
            _, site, day, slot, *rest, p = line.split()
            ref[site, int(day), int(slot)] = tuple(map(int, rest)), float(p)
    pairs = defaultdict(list)
    largest = 0.
    for index, (cell, truth) in found.items():
        year = index[1]//10000
        if later != (year >= 2014):
            continue
        def rate(key, count, value):
            a, b = [v[key, 0]-v[key, year] for v in (hits, denom)]
            return (a+count*value)/(b+count)
        p = rate(cell, 20, rate(cell[:2], 2, .5))
        saved, printed = ref.pop(index)
        assert saved == truth
        largest = max(largest, abs(p-printed))
        pairs[index[1]].append((truth[-1], p))
    assert largest < 1e-8 and not ref
    print("verified", sum(map(len, pairs.values())), "max difference", largest)
    for shift in (0., .1, -.1):
        print("change, error", shift, mean(mean((y-min(1, max(p+shift, 0)))**2
                                            for y, p in group) for group in pairs.values()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("development", type=Path)
    ap.add_argument("later", type=Path)
    args = ap.parse_args()
    stats = recount(args.archive)
    check(stats, args.development, False)
    check(stats, args.later, True)
