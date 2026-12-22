"""Usage: python3 -I experiments/california_files.py LISTING DETECTIONS OTHER [--frozen | --check]   or   --test

Which NOAA drifting-buoy recordings (S285P, S279A) are searched for codas, chosen from published sperm whale click times
(S285A) alone. LISTING has one line per object of the public bucket: name, bytes, MD5, separated by tabs. DETECTIONS is
AllDetections_wGPS.csv. OTHER lists the files reserved by pull request #1429, which are left out.

--frozen writes the split that was used, california-codas-files.csv. It compared the mean positions of whole series, which
can miss two buoys that were close. Without it the detections themselves are compared, as the plan says, and the split
differs. --check lists the encounters of the frozen split that the corrected rule joins. --test runs the self-test.
"""

import bisect
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SEED = 20261222
QUIET, NEAR = 24, 200  # h and km: detections closer than both, on any buoys, are one encounter
MOST = 80  # files with published clicks per encounter, evenly spread; the file after each is added
DEVELOPMENT = 0.4  # share of the encounters, drawn within survey and size class
LONG = 120  # s, a file


def hours(text, form="%Y-%m-%d %H:%M:%S"):
    return (datetime.strptime(text, form) - datetime(2016, 1, 1)).total_seconds() / 3600


def recordings(path):
    """{drift: sorted [(start in h, name, bytes, MD5)]}"""
    out = defaultdict(list)
    for line in open(path):
        name, size, md5 = line.rstrip("\n").split("\t")
        stamp = re.search(r"(20\d{6})_(\d{6})\.flac$", name) or re.search(r"\.(\d{6})(\d{6})\.flac$", name)
        if stamp:
            survey, drift = name.split("/")[2:4]
            start = hours((stamp[1] + stamp[2])[-12:], "%y%m%d%H%M%S")
            out[f"{survey.upper()}_{int(drift.split('_')[1]):03d}"].append((start, name, int(size), md5))
    return {k: sorted(v) for k, v in out.items()}


def detections(path):
    out = defaultdict(list)
    for r in csv.DictReader(open(path)):
        if r["species"] == "Pm" and r["DriftName"][:4] in ("PASC", "CCES"):
            place = [float(r[k]) if r[k] not in ("", "NA") else math.nan for k in ("Latitude", "Longitude")]
            out[r["DriftName"]].append((hours(r["UTC"][:19]), *place))
    return {k: sorted(v) for k, v in out.items()}


def apart(a, b):
    """km between two (hour, latitude, longitude)."""
    return math.hypot((a[1] - b[1]) * 111, (a[2] - b[2]) * 111 * math.cos(math.radians((a[1] + b[1]) / 2)))


def joined(p, q):
    """Whether any detection of p lies within QUIET hours and NEAR km of one of q."""
    times = [r[0] for r in q]
    for a in p:
        for b in q[bisect.bisect_right(times, a[0] - QUIET) : bisect.bisect_left(times, a[0] + QUIET)]:
            if not apart(a, b) >= NEAR:  # an unknown position joins
                return True
    return False


def joined_by_means(p, q):
    """The rule of the frozen split: the mean positions of the two series are compared."""

    def mean(rows):
        good = [r for r in rows if r[1] == r[1] and r[2] == r[2]]
        return [sum(r[k] for r in good) / len(good) if good else math.nan for k in range(3)]

    return p[0][0] < q[-1][0] + QUIET and q[0][0] < p[-1][0] + QUIET and not apart(mean(p), mean(q)) > NEAR


def encounters(marks, joined=joined):
    """Lists of (drift, detections); buoys within NEAR of each other and QUIET hours share an encounter."""
    parts = []
    for drift, rows in marks.items():
        parts.append((drift, [rows[0]]))
        for a, b in zip(rows, rows[1:]):
            if b[0] - a[0] > QUIET:
                parts.append((drift, []))
            parts[-1][1].append(b)
    groups = []
    for p in parts:
        touching = [g for g in groups if any(joined(p[1], q[1]) for q in g)]
        groups = [g for g in groups if g not in touching] + [[p, *(q for g in touching for q in g)]]
    return sorted(groups, key=lambda g: (min(r[0][0] for _, r in g), min(d for d, _ in g)))


def check(files, marks, frozen):
    """Print each group of the corrected rule that holds files of more than one encounter of the frozen split."""
    at = {name: (drift, start) for drift, rows in files.items() for start, name, *_ in rows}
    chosen = defaultdict(list)
    for r in csv.DictReader(open(frozen)):
        if int(r["published_clicks"]):
            chosen[at[r["object"]][0]].append((at[r["object"]][1], int(r["encounter"]), r["part"]))
    groups, mixed = encounters(marks), 0
    for group in groups:
        found = {(e, part) for d, rows in group for t, e, part in chosen[d] if rows[0][0] - 1 < t <= rows[-1][0]}
        if len(found) > 1:
            print("one encounter:", *(f"{e} ({part})" for e, part in sorted(found)))
            print("   detections from", ", ".join(sorted({d for d, _ in group})))
        mixed += len({part for _, part in found}) > 1
    print("encounters with both development and held-out files:", mixed)
    print(len(groups), "groups of detections,", len(encounters(marks, joined_by_means)), "by the frozen rule")


def self_test():
    # A buoy drifts 1,110 km north in 20 days. The other passes it on day 1, far from the mean position of the first.
    long = [(h, 30 + h / 48, -120.0) for h in range(480)]
    near, far, late = [(24.0, 30.5, -120.0)], [(24.0, 30.5, -117.0)], [(504.0, 40.0, -120.0)]
    assert joined(long, near) and joined(near, long) and not joined_by_means(long, near)
    assert not joined(long, far) and not joined(far, long)  # 287 km at every shared time
    assert not joined(long, late) and joined(long, [(502.0, 40.0, -120.0)])  # 25 h and 23 h after the last
    assert not joined(long, [(24.0, 39.0, -120.0)])  # a place the buoy reached, 17 days later
    assert len(encounters({"a": long, "b": near})) == 1 and len(encounters({"a": long, "b": far})) == 2
    # Two series that do not touch are one encounter through a third.
    link = {"a": [(0.0, 30.0, -120.0)], "b": [(30.0, 30.0, -120.0)], "c": [(15.0, 31.0, -120.0)]}
    assert len(encounters(link)) == 1 and len(encounters({k: link[k] for k in "ab"})) == 2
    print("self-test passed")


def main():
    if "--test" in sys.argv:
        return self_test()
    files, marks = recordings(sys.argv[1]), detections(sys.argv[2])
    if "--check" in sys.argv:
        return check(files, marks, Path(__file__).with_name("california-codas-files.csv"))
    other = {line.split("/")[-1].strip() for line in open(sys.argv[3])}
    chosen = []
    for group in encounters(marks, joined_by_means if "--frozen" in sys.argv else joined):
        hit, follow = [], {}
        for drift, rows in group:
            times, own = [r[0] for r in rows], files.get(drift, [])
            for i, f in enumerate(own):
                n = bisect.bisect_left(times, f[0] + LONG / 3600) - bisect.bisect_left(times, f[0])
                if n and f[1].split("/")[-1] not in other:
                    hit.append((*f, n))
                    if i + 1 < len(own):
                        follow[f[1]] = (*own[i + 1], 0)
        hit = sorted(set(hit))
        if len(hit) > MOST:
            hit = [hit[int((k + 0.5) * len(hit) / MOST)] for k in range(MOST)]
        some = {f[1]: f for f in (follow[h[1]] for h in hit if h[1] in follow) if f[1].split("/")[-1] not in other}
        some.update({h[1]: h for h in hit})
        if hit:
            chosen.append((len(hit), sorted(some.values())))
    strata = defaultdict(list)
    for k, (n, rows) in enumerate(chosen):
        strata[rows[0][1].split("/")[2], (n >= 3) + (n >= 15)].append(k)
    rng, held = random.Random(SEED), {}
    for _, members in sorted(strata.items()):
        rng.shuffle(members)
        cut = round(DEVELOPMENT * len(members))
        held.update({k: "development" if i < cut else "held-out" for i, k in enumerate(members)})
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["encounter", "part", "published_clicks", "bytes", "md5", "object"])
    total = Counter()
    for k, (_, rows) in enumerate(chosen):
        for _, name, size, md5, n in rows:
            out.writerow([k + 1, held[k], n, size, md5, name])
            total[held[k]] += size
            total[held[k] + " files"] += 1
        total[held[k] + " encounters"] += 1
    print(dict(total), file=sys.stderr)


if __name__ == "__main__":
    main()
