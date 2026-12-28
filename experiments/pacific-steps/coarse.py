#!/usr/bin/env python3
"""Which gaps of the Pacific coda tables are written down in steps of 12.5 ms? And copies of the tables to try what depends on them.

  coarse.py days TABLE              the days, places and clans with coarse rows
  coarse.py write TABLE OUT KIND    a copy: `without` the coarse rows; `loose`, each coarse gap moved evenly within its step; `sham1`, `sham2`, without as many rows of other days; `same`, unchanged

A row is coarse if it is dated from 24 June 1992 to 28 April 1993, or 7 June 1992 in the Gulf of Mexico, and every gap is a multiple of 5 ms. TABLE is pacific_coda_data.csv of S02 or
IDcallR_SpermWhaleCodas.csv of S19. Standard library only.
"""
import csv, datetime, random, re, sys
from collections import Counter, defaultdict

FIRST, LAST, STEP, SLACK = datetime.date(1992, 6, 1), datetime.date(1993, 4, 30), 12.5, 0.051


def day(text):
    """1992-06-24 in S02, 6/24/1992 in S19. None where only the year is known"""
    m = re.fullmatch(r"(\d{4})-(\d\d?)-(\d\d?)", text) or re.fullmatch(r"(\d\d?)/(\d\d?)/(\d{4})", text)
    if not m: return None
    a, b, c = map(int, m.groups()); return datetime.date(a, b, c) if a > 1000 else datetime.date(c, a, b)


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f: r = csv.reader(f); head = next(r); return head, list(r)


def coarse(head, rows):
    """For each row: is it coarse?"""
    gaps = [i for i, c in enumerate(head) if re.fullmatch(r"ICI\d+", c)]; when = head.index("date"); out = []
    for r in rows:
        d = day(r[when]); v = [1000 * float(r[i]) for i in gaps if r[i] not in ("", "NA") and float(r[i]) > 0]
        out.append(bool(d and FIRST <= d <= LAST and v and all(abs(x - 5 * round(x / 5)) < SLACK for x in v)))
    return out, gaps, when


def days(path):
    head, rows = read(path); is_coarse, _, when = coarse(head, rows); place = head.index("loc" if "loc" in head else "recloc"); clan = head.index("clan_name") if "clan_name" in head else None
    print(f"{sum(is_coarse)} of {len(rows)} rows are coarse")
    for name, key in (("day", lambda r: (day(r[when]).isoformat(), r[place])), ("place", lambda r: r[place]), ("clan", lambda r: r[clan])):
        if name == "clan" and clan is None: continue
        every, some = Counter(key(r) for r in rows if name != "day" or day(r[when])), Counter(key(r) for r, c in zip(rows, is_coarse) if c)
        print(f"by {name}:", ", ".join(f"{' '.join(k) if isinstance(k, tuple) else k} {n} of {every[k]}" for k, n in sorted(some.items())))


def write(path, out, kind):
    head, rows = read(path); is_coarse, gaps, when = coarse(head, rows); keep, rng = [True] * len(rows), random.Random(20261226)
    if kind == "without": keep = [not c for c in is_coarse]
    if kind.startswith("sham"):                              # whole other days, drawn at random, until as many rows are gone
        by = defaultdict(list)
        for i, r in enumerate(rows):
            d = day(r[when])
            if d and not FIRST <= d <= LAST: by[d].append(i)
        order = sorted(by); random.Random(int(kind[4:])).shuffle(order); left = sum(is_coarse)
        for d in order:
            if len(by[d]) <= left + 20:
                left -= len(by[d])
                for i in by[d]: keep[i] = False
            if left <= 0: break
    if kind == "loose":
        length = head.index("duration" if "duration" in head else "totdur")
        for r, c in zip(rows, is_coarse):
            if c:
                moved = 0.
                for i in gaps:
                    if r[i] not in ("", "NA") and float(r[i]) > 0: was = float(r[i]); r[i] = repr(round(was + rng.uniform(-STEP, STEP) / 2000, 6)); moved += float(r[i]) - was
                r[length] = repr(round(float(r[length]) + moved, 6))                    # the length of the call follows its gaps
    raw = open(path, "rb").read(3); end = "\r\n" if b"\r\n" in open(path, "rb").read(4000) else "\n"
    with open(out, "w", newline="", encoding="utf-8-sig" if raw == b"\xef\xbb\xbf" else "utf-8") as f: w = csv.writer(f, lineterminator=end); w.writerow(head); w.writerows(r for r, k in zip(rows, keep) if k)
    print(kind, sum(keep), "rows")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "days": days(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == "write" and sys.argv[4] in ("without", "loose", "sham1", "sham2", "same"): write(*sys.argv[2:])
    else: print(__doc__); sys.exit(sys.argv[1:] != ["--help"])
