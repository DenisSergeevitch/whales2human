#!/usr/bin/env python3
"""Which hours are read? Hours with a loud whale, far from all sound that we have opened before, shared out evenly.

    python3 choose_hours.py hours.csv [CLOSED]        CLOSED: a folder with a list of hours that another test needs unopened. Only the program looks into it

1. ../deep-gulf/trains.csv.gz (T-2666, @abarsegov) lists the rows of clicks of single whales in the first two minutes of the hourly files. An hour counts with its loudest row, 21 dB or more over the noise.
2. Out: hours less than 2 days from any recording that T-2871 or T-2959 opened at this recorder, S9 from 2 April 2020 on (it holds the sound of S7, #2700), and hours within 3 h of the closed ones.
3. From the loudest down, each at least 2 days from those taken before. 28 hours a place, the same number from each of its recorders. Where a recorder has fewer, the others of the place give more.
"""
import csv, datetime as dt, gzip, hashlib, json, pathlib, sys
from collections import defaultdict
import gulf
import whale as w

LEVEL, DAYS, HOURS, PLACE = 21., 2 * 86400., 3 * 3600., 28
OLD = gulf.HERE.parent


def clock(s): return dt.datetime.strptime(s.rstrip("Z"), "%Y%m%d_%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp()


def opened():
    o = defaultdict(list)
    for r in csv.DictReader(open(OLD / "seabed-copy/recordings.csv")):
        if r["recording"].startswith("g_"): o[r["deployment"]] += [float(r["call_clock"]) - 4080, float(r["call_clock"]) + 720]        # 140 minutes around a call, as two hours
    for r in csv.DictReader(open(OLD / "gulf-fast-start/recordings.csv")): o[r["deployment"]].append(clock(r["start"]))
    for f, k in (("practice-hours.csv", "hour"), ("practice-calls.csv", "file")): o["dep01_s6"] += [clock(r[k]) for r in csv.DictReader(open(OLD / "gulf-fast-start" / f))]
    return o


def closed(folder, d):
    f = pathlib.Path(folder) / (d + ".json"); return [clock(n[-21:-6]) for n, o in json.loads(f.read_text()).items() if not isinstance(o, str) and any(p[3] for p in o)]


if __name__ == "__main__":
    loud = defaultdict(dict); known = opened(); lists = {}; shut = sys.argv[2] if sys.argv[2:] else None
    for r in csv.DictReader(gzip.open(OLD / "deep-gulf/trains.csv.gz", "rt")): loud[r["recorder"]][r["file"]] = max(loud[r["recorder"]].get(r["file"], -99.), float(r["level"]))
    for d in gulf.RECORDERS:
        away = [closed(shut, d) if shut else [], known[d]]; took = []; count = [0] * 4
        for level, f in sorted(((v, k) for k, v in loud[d].items() if v >= LEVEL), reverse=True):
            c = clock(f); count[0] += 1
            if d == "dep04_s9" and f >= "20200402" or any(abs(c - k) < DAYS for k in away[1]): continue
            count[1] += 1
            if any(abs(c - k) <= HOURS + 1 for k in away[0]): continue
            count[2] += 1
            if all(abs(c - k) >= DAYS for _, k, _ in took): took.append((level, c, f))
        lists[d] = took; print(f"{d:11s} {gulf.RECORDERS[d]['place']:9s} loud hours {count[0]:4d}, far from known sound {count[1]:4d}, far from closed hours {count[2]:4d}, two days apart {len(took):3d}")
    out = []
    for p in dict.fromkeys(r["place"] for r in gulf.RECORDERS.values()):
        D = [d for d, r in gulf.RECORDERS.items() if r["place"] == p]; n = {d: 0 for d in D}
        while sum(n.values()) < PLACE and any(n[d] < len(lists[d]) for d in D): d = min((d for d in D if n[d] < len(lists[d])), key=lambda d: (n[d], D.index(d))); n[d] += 1
        for d in D:
            files = {w.stamp(a) + "Z": (a, b, m) for a, b, m in w.recordings(d)}; out += [dict(deployment=d, place=p, file=files[f][0], bytes=files[f][1], md5=files[f][2], level=level) for level, _, f in lists[d][:n[d]]]
        print(f"{p}: {sum(n.values())} hours,", ", ".join(f"{d} {k}" for d, k in n.items()))
    had = {r["md5"] for f in ("gulf-fast-start/recordings.csv", "seabed-copy/recordings.csv") for r in csv.DictReader(open(OLD / f))}; assert len({r["md5"] for r in out}) == len(out) and not had & {r["md5"] for r in out}, "one recording twice, or one that was opened before"
    with open(sys.argv[1], "w", newline="") as f: o = csv.DictWriter(f, list(out[0])); o.writeheader(); o.writerows(out)
    if shut: print("SHA-256 of the closed list:", hashlib.sha256(b"".join((pathlib.Path(shut) / (d + ".json")).read_bytes() for d in gulf.RECORDERS)).hexdigest())
    print(len(out), "hours,", round(sum(r["bytes"] for r in out) / 1e9), "GB")
