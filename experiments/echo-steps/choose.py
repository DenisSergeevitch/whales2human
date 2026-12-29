#!/usr/bin/env python3
"""Which recordings and which stretches of four minutes are read? Only sound whose echoes nobody in this project has looked at at full quality.

    python3 choose.py hours hours.csv            whole recordings with whales that hunt, for all steps
    python3 choose.py calls stretches.csv        four minutes around known calls, for the second step
    python3 choose.py lot lot.csv                recordings drawn by lot, whales or not

What we know of this sound beforehand comes from older readings, never from an echo at full quality:
heard.csv.gz                     T-2639 read copies of these recordings with 10,000 samples a second. In two fixed minutes of every 37.5 it looked for a line of echoes off the sea surface, and once more with time turned round, where none can be.
                                 Here are its minutes with a score of 6 or more in either direction. On the copies of Ladd Seamount's deep recorder T-2639 had learned its rules, and these minutes were not kept.
                                 So the same program (../pacific-fast-start/scan.py) read these copies again on 27 December, before the plan.
../rocky-islands/looked.csv.gz   T-3987 counted clicks of 28 dB or more over the noise in 9 or 72 seconds of most recordings, and nothing else.
../pacific-fast-start/calls.csv  the calls that T-2639 found in the same copies.
opened_elsewhere.csv             recordings of these recorders that other people name in pull requests which are not merged yet, taken on 27 December from their public lists. They count as read, too.

HOURS. A recording can be chosen if one of its two minutes has a high score, and the same minute turned round less than 5, with an echo of 60 ms or more. How high? Each recorder has its own limit: the lowest of 6, 7, 8, 9 and 10 at which it has at least PURE times as many such minutes as it has the other way round (turned round high, the right way less than 5).
At seven recorders no limit does it: Kona 13 and 15, Kauai 01 and 02, Pearl and Hermes A 04 and 05, Howland. They give nothing, but for Howland, which takes part with a limit of 6: a machine clicks there (T-3987), and we want to see whether the first step notices.
Of Pearl and Hermes B 13 to 16 and Wake 03 T-2639 had no copy. There a recording needs FEW loud clicks in the first look. Kona 31 to 33 have no copy either and give nothing: there loud clicks alone mean dolphins (T-3987).
Out are all recordings that had been read for echoes at full quality (OPENED), and all that begin less than a day from one of them at the same place.
At each place every hydrophone gives EACH recordings at most, those with the highest score first, then those with the most loud clicks, each a day or more from those taken before. Kona with its many hydrophones gives PLACE at most.
CALLS. All calls of T-2639 that are not song, less those in recordings read before. Out are two recorders whose sound drops out for some hundredths of a second again and again, because the edges look like clicks (T-3086).
Calls of one recorder less than two hours apart are one encounter. An encounter gives four stretches at most, drawn by lot. Pearl and Hermes A gives 300 at most, encounter by encounter in an order drawn by lot.
LOT. What does the finder say in hours that nobody chose? LOT recordings of each place, drawn from all recordings of 30 MB or more between the first and the last day of its recorders, a day or more from those read before.
"""
import bisect, csv, gzip, pathlib, sys
from collections import Counter, defaultdict
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; OLD = HERE.parent; sys.path.insert(0, str(OLD / "rocky-islands"))
import places, islands
import whale as w
from choose_hours import FEW as LOUD, OPENED, SECONDS
from read_islands import pieces

LISTS = [*OPENED, "rocky-islands/recordings.csv", "echo-steps/known_recordings.csv", "echo-steps/opened_elsewhere.csv"]
SCORES, PURE, TURNED, SOONEST, EACH, PLACE, LOT, AWAY, APART = (6., 7., 8., 9., 10.), 4., 5., 60., 25, 50, 5, 86400., 86400.              # ms: earliest echo; recordings; s
OUT, ENCOUNTER, FOUR, MOST, TILE = ("kauai_a_01", "phr_a_05"), 7200., 4, {"PHR A": 300}, 240.       # s; stretches; s
NAMES = dict(hawaii="hawaii_k", howland="howland_a", kauai="kauai_a", saipan="saipan_a", wake="wake_s", phr_a="phr_a", phr_b="phr_b")


def clock(stamp): return w.clock(f"x_{stamp[-13:]}.")


def opened():
    """Every recording that has been read for echoes at full quality: place -> times, and the names (recorder, time)."""
    import re
    T, N = defaultdict(set), set()
    for f in LISTS:
        for r in csv.DictReader(open(OLD / f)):
            m = re.match(r"(?:p_)?([A-Za-z]+_[A-Za-z]+)_(\d+)_(?:\d{3}_)?(?:20)?(\d{6}_\d{6})(?:[._]|$)", (r.get("file") or r.get("recording")).rsplit("/", 1)[-1])
            if m and (d := f"{m[1]}_{m[2]}".lower()) in islands.RECORDERS: T[islands.RECORDERS[d]["place"]].add(clock(m[3])); N.add((d, m[3]))
    return T, N


def files(deployments):
    with get_context("fork").Pool(8) as p: return {d: [(clock(w.stamp(n)), n, s, m) for n, s, m in r] for d, r in zip(deployments, p.map(w.recordings, deployments))}


def limits(R):
    """The limit of each recorder that T-2639 had read, None if there is no good one."""
    o = {}
    for d in sorted({r["deployment"] for r in R}):
        q = [(float(r["score"]), float(r["turned"]), float(r["delay_ms"])) for r in R if r["deployment"] == d]; n = lambda x: (sum(a >= x and b < TURNED and ms >= SOONEST for a, b, ms in q), sum(b >= x and a < TURNED for a, b, _ in q)); good = [x for x in SCORES if n(x)[0] >= max(1, PURE * n(x)[1])]; o[d] = good[0] if good else SCORES[0] if d == "howland_a_01" else None; print(f"{d:14s} limit {o[d]}, minutes there {n(o[d] or SCORES[0])[0]}, the other way round {n(o[d] or SCORES[0])[1]}")
    return o


def hours(out):
    T, _ = opened(); R = list(csv.DictReader(gzip.open(HERE / "heard.csv.gz", "rt"))); L = limits(R); best = {}
    for r in R:
        if L[r["deployment"]] and float(r["score"]) >= L[r["deployment"]] and float(r["turned"]) < TURNED and float(r["delay_ms"]) >= SOONEST: k = r["deployment"], r["file"]; best[k] = max(best.get(k, (0, 0)), (1, float(r["score"])))
    for r in csv.DictReader(gzip.open(OLD / "rocky-islands" / "looked.csv.gz", "rt")):
        if r["deployment"] in L or r["deployment"] not in islands.RECORDERS or islands.RECORDERS[r["deployment"]]["place"] in ("Samoa", "Kona"): continue
        k, n = int(r["pieces"]), int(r["loud"])
        if n >= LOUD[k]: best[r["deployment"], r["start"]] = 0, 60 * n / SECONDS[k]
    C = defaultdict(list); D = sorted({d for d, _ in best}); F = files(D); at = {(d, w.stamp(n)): (t, n, s, m) for d in D for t, n, s, m in F[d]}; count = Counter()
    for (d, f), (kind, v) in best.items():
        q = islands.RECORDERS[d]; p = q["place"]; u = p, q["hydrophone"]; t, name, size, md5 = at[d, f]
        if not q["first_day"].replace("-", "") <= f[:8] <= q["last_day"].replace("-", ""): continue
        count[u] += 1
        if any(abs(t - x) < AWAY for x in T[p]): continue
        C[u].append((-kind, -v, t, d, name, size, md5))
    L = {}
    for u in sorted(C):
        took = []
        for x in sorted(C[u]):
            if len(took) < EACH and all(abs(x[2] - y[2]) >= APART for y in took): took.append(x)
        L[u] = took
    kona = sorted((x for u in L if u[0] == "Kona" for x in L[u]))[PLACE:]
    for u in L: L[u] = [x for x in L[u] if x not in kona]; print(f"{u[0]:12s} hydrophone {u[1]:4s} could be chosen {count[u]:4d}, far from known sound {len(C[u]):4d}, taken {len(L[u]):3d}, by echo lines {sum(x[0] < 0 for x in L[u])}")
    with open(out, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n"); o.writerow("place hydrophone deployment file bytes md5 by score".split()); [o.writerow([*u, x[3], x[4], x[5], x[6], "echo line" if x[0] else "loud clicks a minute", round(-x[1], 2)]) for u in L for x in sorted(L[u], key=lambda x: x[2])]
    A = [x for v in L.values() for x in v]; print(len(A), "recordings,", round(sum(x[5] for x in A) / 1e9), "GB;", ", ".join(f"{p} {sum(len(L[u]) for u in L if u[0] == p)}" for p in dict.fromkeys(u[0] for u in L)))


def when(j): return j, pieces(j)


def calls(out):
    _, N = opened(); C = defaultdict(list); rng = np.random.default_rng(20261227)
    for r in csv.DictReader(open(OLD / "pacific-fast-start" / "calls.csv")):
        a, b = r["recorder"].rsplit("_", 1); d = f"{NAMES.get(a, a)}_{b}"
        if d in islands.RECORDERS and d not in OUT and not float(r["song"] or 0) > 0: C[d].append(float(r["utc"]))
    F = files(sorted(C)); J = []
    for d in C:
        t0 = [x[0] for x in F[d]]
        for t in sorted(C[d]):
            i = bisect.bisect_right(t0, t) - 1
            if i >= 0 and t - t0[i] < 6 * 3600 and (d, w.stamp(F[d][i][1])[2:]) not in N: J.append((t, d, *F[d][i][1:]))
    with get_context("fork").Pool(8) as p: P = dict(p.imap_unordered(when, sorted({x[2] for x in J}), 4))
    E, last = defaultdict(list), {}
    for t, d, name, size, md5 in sorted(J, key=lambda x: (x[1], x[0])):
        q = P[name]; k = max((i for i in range(len(q) - 1) if q[i][1] <= t + .001), default=None)
        if k is None or q[k][0] + t - q[k][1] >= q[-1][0]: continue
        e = last[d][1] if d in last and t - last[d][0] < ENCOUNTER else sum(len(v) for v in E.values()); last[d] = t, e; x = (name, int((q[k][0] + t - q[k][1]) // TILE), size, md5); K = E[d]
        if not K or K[-1][0] != e: K.append((e, []))
        if x not in K[-1][1]: K[-1][1].append(x)
    R, by = [], defaultdict(list); [by[islands.RECORDERS[d]["place"]].append((d, e, v)) for d in sorted(E) for e, v in E[d]]
    for p in sorted(by):
        n = 0
        for i in rng.permutation(len(by[p])):
            d, e, v = by[p][i]; v = sorted(v[j] for j in rng.permutation(len(v))[:FOUR])
            if n + len(v) > MOST.get(p, 10 ** 9): break
            n += len(v); R += [dict(place=p, deployment=d, encounter=e, file=x[0], tile=x[1], bytes=x[2], md5=x[3]) for x in v]
        q = [r for r in R if r["place"] == p]; print(f"{p:12s} encounters {len(by[p]):4d}, taken {len({r['encounter'] for r in q}):3d}, stretches {len(q)}")
    with open(out, "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(sorted(R, key=lambda r: (r["place"], r["deployment"], w.stamp(r["file"]), r["tile"])))
    print(len(R), "stretches of four minutes in", len({r["file"] for r in R}), "recordings")


def lot(out):
    T, _ = opened(); D = sorted(d for d in islands.RECORDERS if islands.RECORDERS[d]["place"] != "Samoa"); F = files(D); rng = np.random.default_rng(227); R = []; P = defaultdict(list)
    for d in D:
        q = islands.RECORDERS[d]
        for t, n, s, m in F[d]:
            if s >= 30_000_000 and q["first_day"].replace("-", "") <= w.stamp(n)[:8] <= q["last_day"].replace("-", "") and all(abs(t - x) >= AWAY for x in T[q["place"]]): P[q["place"]].append((q["place"], q["hydrophone"], d, n, s, m, "lot", ""))
    for p in sorted(P): R += [P[p][i] for i in sorted(rng.permutation(len(P[p]))[:LOT])]; print(f"{p:12s} {len(P[p])} recordings, {LOT} drawn")
    with open(out, "w", newline="") as f: o = csv.writer(f, lineterminator="\n"); o.writerow("place hydrophone deployment file bytes md5 by score".split()); o.writerows(R)


if __name__ == "__main__": dict(lot=lot, hours=hours, calls=calls)[sys.argv[1]](*sys.argv[2:])
