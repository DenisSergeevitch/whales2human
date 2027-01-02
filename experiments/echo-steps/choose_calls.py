#!/usr/bin/env python3
"""The second list of stretches with calls. The first one (choose.py calls) held none: T-3086 had read all 528 stretches before and found no call in them (plan.md, notes).

    python3 choose_calls.py stretches2.csv

T-3086 read this archive at full quality wherever the poorer copies had calls, found 976 at 16 recorders, and looked at pictures of them. At ten recorders whose sound it read itself they are calls beyond doubt (vote "yes" in ../who-calls-next/every-recorder.csv).
Here is every stretch of four minutes at these ten recorders whose middle (the last one of a recording can be shorter) lies within NEAR seconds of one of the calls, before or after,
but none in a recording that the remover has met: neither while its settings were chosen nor in the rehearsal (known_recordings.csv).
Pearl and Hermes B 13, 15 and 16 are left out. T-2994 found their calls, and every one with an echo had served to choose the settings.
Calls of one recorder less than two hours apart are one encounter, as in choose.py.
The column before says who had read it: "T-3086" this very stretch, "recording" some other part of the recording, by any list of this project, empty: nobody.
"""
import csv, sys
from collections import Counter, defaultdict
from multiprocessing import get_context
import choose as ch
from choose import w, islands, OLD

NEAR = 1800.                                                     # s
rows = lambda f: list(csv.DictReader(open(OLD / f)))

if __name__ == "__main__":
    found = {r["deployment"] for r in rows("deep-callers/deployments.csv")}; yes = sorted(r["deployment"] for r in rows("who-calls-next/every-recorder.csv") if r["vote"] == "yes" and r["deployment"] not in found)
    calls = defaultdict(list); [calls[r["deployment"]].append(float(r["clock"])) for r in rows("who-calls-next/calls.csv") if r["deployment"] in yes]
    met = {(r["file"].split("/")[1][6:-4], w.stamp(r["file"])) for r in rows("echo-steps/known_recordings.csv")}; read = {(r["deployment"], r["file"], int(r["stretch"])) for r in rows("who-calls-next/stretches.csv")}; names = ch.opened()[1]
    F = ch.files(yes); J = [(d, *x) for d in yes for x in F[d] if any(x[0] - NEAR - 7200 < t < x[0] + NEAR + 6 * 3600 for t in calls[d])]
    with get_context("fork").Pool(8) as p: P = dict(p.imap_unordered(ch.when, [x[2] for x in J], 4))
    R, left = [], Counter()
    for d, _, name, size, md5 in sorted(J, key=lambda x: (x[0], x[1])):
        q = P[name]; T = sorted(calls[d]); E = [0]; [E.append(E[-1] + (b - a >= ch.ENCOUNTER)) for a, b in zip(T, T[1:])]
        for tile in range(int(q[-1][0] // ch.TILE) + 1):
            m = (tile * ch.TILE + min((tile + 1) * ch.TILE, q[-1][0])) / 2; k = max((i for i in range(len(q) - 1) if q[i][0] <= m), default=None)
            if k is None: continue
            t = q[k][1] + m - q[k][0]; i = min(range(len(T)), key=lambda i: abs(T[i] - t))
            if abs(T[i] - t) > NEAR: continue
            if (d, w.stamp(name)) in met: left[d] += 1; continue
            R.append(dict(place=islands.RECORDERS[d]["place"], deployment=d, encounter=E[i], file=name, tile=tile, bytes=size, md5=md5, before="T-3086" if (d, w.stamp(name), tile) in read else "recording" if (d, w.stamp(name)[2:]) in names else ""))
    with open(sys.argv[1], "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)
    for d in yes: q = [r for r in R if r["deployment"] == d]; print(f"{d:12s} {islands.RECORDERS[d]['place']:12s} {len(calls[d]):4d} calls known; taken {len(q):4d} stretches of {len({r['encounter'] for r in q})} encounters, read by T-3086 {sum(r['before'] == 'T-3086' for r in q):3d}, in a recording that was opened {sum(r['before'] == 'recording' for r in q):3d}, never opened {sum(r['before'] == '' for r in q):3d}; left out, the remover knows the recording {left[d]}")
    print(len(R), "stretches in", len({r["file"] for r in R}), "recordings, encounters", len({(r["deployment"], r["encounter"]) for r in R}))
