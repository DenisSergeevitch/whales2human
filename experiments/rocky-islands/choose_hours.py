#!/usr/bin/env python3
"""Which recordings are read? Those with loud whales, far from all island sound that we have opened before.

    python3 choose_hours.py join looked.csv.gz LOOKED.csv [...]        puts the tables of first_look.py into one: recorder, start, pieces looked at, loud clicks in them
    python3 choose_hours.py looked.csv.gz hours.csv

1. A recording can be chosen if it has FEW loud clicks or more (28 dB or more over the noise) in the pieces that we looked at.
2. Out are recordings from before the first and after the last day in recorders.csv (the recorder may have been on deck), and those less than two days from any that we opened at this place before. The lists of these stand in OPENED.
3. At each place every hydrophone gets EACH recordings, from the most loud clicks a minute down, each at least a day from those taken before. If the place then has fewer than PLACE, its hydrophones give more in turn, until it has them or nothing is left.
No echo has a part in this: nothing but the number of loud clicks is known of these recordings.
"""
import csv, gzip, re, sys
from collections import Counter, defaultdict
import islands
import whale as w

OPENED = ["seabed-copy/recordings.csv", "distil-echoes/recordings.csv", "echo-tells-who/recordings.csv", "deep-callers/recordings.csv", "deep-callers/samoa/recordings.csv", "who-calls-next/recordings.csv", "own-clicks/recordings.csv"]
FEW, SECONDS = {4: 5, 1: 2}, {4: 72., 1: 9.}                                       # by the number of pieces: loud clicks, seconds of sound
AWAY, APART, EACH, PLACE = 2 * 86400., 86400., 30, 60
OLD = islands.HERE.parent


def join(out, tables):
    R = {}
    for t in tables:
        for r in csv.DictReader(open(t)): n = r["loud"].split(); R[r["deployment"], w.stamp(r["file"])] = len(n), sum(map(int, n))
    with gzip.GzipFile(out, "wb", mtime=0) as f: f.write(("deployment,start,pieces,loud\n" + "".join(f"{d},{s},{k},{n}\n" for (d, s), (k, n) in sorted(R.items()))).encode())
    print(len(R), "recordings")


def opened(lists=OPENED):
    """place: times of all recordings that were opened before. The names of the 10 kHz copies tell the same recorder and time."""
    o = defaultdict(set)
    for f in lists:
        for r in csv.DictReader(open(OLD / f)):
            m = re.match(r"([A-Za-z]+_[A-Za-z]+)_(\d+)_(?:\d{3}_)?(\d{6}_\d{6})[._]", (r.get("file") or r.get("recording")).rsplit("/", 1)[-1])
            if m and (d := f"{m[1]}_{m[2]}".lower()) in islands.RECORDERS: o[islands.RECORDERS[d]["place"]].add(w.clock(f"x_{m[3]}."))
    return o


if __name__ == "__main__":
    if sys.argv[1] == "join": join(sys.argv[2], sys.argv[3:]); sys.exit()
    known = opened(); C, n = defaultdict(list), defaultdict(Counter)
    for r in csv.DictReader(gzip.open(sys.argv[1], "rt")):
        k, loud, d = int(r["pieces"]), int(r["loud"]), r["deployment"]; q = islands.RECORDERS.get(d); u = q and (q["place"], q["hydrophone"])
        if not q: continue
        n[u]["looked"] += 1
        if loud < FEW[k] or not q["first_day"].replace("-", "") <= r["start"][:8] <= q["last_day"].replace("-", ""): continue
        t = w.clock(f"x_{r['start'][2:]}."); n[u]["loud"] += 1
        if any(abs(t - x) < AWAY for x in known[u[0]]): continue
        n[u]["far"] += 1; C[u].append((60 * loud / SECONDS[k], t, d, r["start"]))
    L = {}
    for u in sorted(n):
        took = []
        for x in sorted(C[u], key=lambda x: (-x[0], x[1])):
            if all(abs(x[1] - y[1]) >= APART for y in took): took.append(x)
        L[u] = took; print(f"{u[0]:12s} hydrophone {u[1]:4s} looked at {n[u]['looked']:6d}, loud {n[u]['loud']:5d}, far from known sound {n[u]['far']:5d}, a day apart {len(took):4d}")
    out, F = [], {}
    for p in dict.fromkeys(u[0] for u in L):
        U = [u for u in L if u[0] == p]; m = {u: min(EACH, len(L[u])) for u in U}
        while sum(m.values()) < PLACE and any(m[u] < len(L[u]) for u in U): u = min((u for u in U if m[u] < len(L[u])), key=lambda u: (m[u], u)); m[u] += 1
        for u in U:
            for v, t, d, s in sorted(L[u][:m[u]], key=lambda x: x[1]):
                if d not in F: F[d] = {w.stamp(a): (a, b, c) for a, b, c in w.recordings(d)}
                a, b, c = F[d][s]; out.append(dict(place=p, hydrophone=u[1], deployment=d, file=a, bytes=b, md5=c, loud_a_minute=round(v, 1)))
        print(f"{p}: {sum(m.values())} recordings,", ", ".join(f"{u[1]} {k}" for u, k in m.items()))
    with open(sys.argv[2], "w", newline="") as f: o = csv.DictWriter(f, list(out[0])); o.writeheader(); o.writerows(out)
    assert len({r["md5"] for r in out}) == len(out), "one recording twice"
    near = opened(["pacific-fast-start/recordings.csv"]); print(sum(any(abs(w.clock(r["file"]) - x) < AWAY for x in near[r["place"]]) for r in out), "of them lie less than two days from a recording of T-2639 (10 kHz copies, calls and echoes off the surface only)")
    print(len(out), "recordings,", round(sum(r["bytes"] for r in out) / 1e9), "GB,", len({r["deployment"] for r in out}), "recorders,", len({(r["place"], r["hydrophone"]) for r in out}), "hydrophones at", len({r["place"] for r in out}), "places")
