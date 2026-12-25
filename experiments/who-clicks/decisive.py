"""decisive.py TABLE.csv CLICKS_DIR META.yaml FILES.txt PROCESSES OUT_DIR

What lies behind questions 1 and 2, for checks without the sound.
decisive.csv: for each whale and minute that decides a case, its clicks at each hydrophone, ms from the start of the minute, clocks corrected.
curves.csv: for each case of question 1 the curves from which its three voices are read: how strongly the clicks repeat themselves after each lag, rule 10.
example.csv: the same for two whales in the clearest minute, at their own group and at the other one."""
import contextlib
import io
import sys
from collections import Counter, defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import voices

trains, smooth, spacing, heard, curve = voices.trains, voices.gaussian_filter1d, voices.spacing, [], [None]


def tapped(T, seconds, far):
    heard[:] = [(T, g) for g in trains(T, seconds, far)]
    return iter([g for _, g in heard])


def smoothed(*a):
    curve[0] = smooth(*a)
    return curve[0]


voices.trains, voices.gaussian_filter1d, voices.spacing = tapped, smoothed, lambda cuts: (spacing(cuts)[0], curve[0])


def one(job, clicks, meta):
    name, wanted = job
    return [(r[0], r[1], round(r[6], 3), {voices.NAMES[c]: (T[c][k[k >= 0]] - s) * 1000 for c, k in sorted(g.items())}, r[-17], r[-15], r[-7])
            for r, (T, (s, a, g, tau)) in zip(voices.rows(name, clicks, meta), heard) if (r[0], r[1], round(r[6], 3)) in wanted]


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        import score as q
    R, use, clearest, read = q.R, Counter(), (0,), set()
    for s, t, i, j in q.two:
        o = "AB".replace(s, "")
        if q.clear[s][i] and q.clear[s][j] and q.turn(i, j) >= 3:
            use.update([i, j] * (int(q.clear["C"][i]) + int(q.clear[o][i])))
            read.update(x for f in ("C", o) if q.clear[f][i] for x in ((i, s), (j, s), (i, f)))
            if i < j and q.clear[o][i] and q.clear[o][j] and q.gap(R["voice" + s][i], R["voice" + s][j]) >= q.DIFFER:
                clearest = max(clearest, (min(R["quality" + f][k] for f in "AB" for k in (i, j)), s, i, j))
        if q.clear[""][i] and q.clear[""][j] and q.turn(i, j) >= 5:
            for m in (m for k in (60, 120, 180) for m in q.heard.get((s, t + k), []) if q.clear[""][m] and q.turn(m, i) <= 2 and q.turn(m, j) >= 3):
                use.update([i, j, m])
    start, wanted, cases = {voices.when(n): n for n in Path(sys.argv[4]).read_text().split()}, defaultdict(set), Counter()
    for i, n in use.items():
        name = start[R["time"][i] // 600 * 600]
        wanted[name].add((R["time"][i], R["site"][i], R["way"][i]))
        cases[name] += n
    with Pool(int(sys.argv[5])) as p:
        got = [x for r in p.imap(partial(one, clicks=sys.argv[2], meta=sys.argv[3]), sorted(wanted.items())) for x in r]
    with open(Path(sys.argv[6]) / "decisive.csv", "w") as f:
        print("time,site,way,hydrophone,clicks", file=f)
        for t, s, way, g, *_ in got:
            for name, ms in g.items():
                print(f"{t:.10g}", s, f"{way:.3f}", name, " ".join(f"{x:.1f}" for x in ms), sep=",", file=f)
    curves, show = {x[:3]: x[4:] for x in got}, voices.LAG >= 5.5
    with open(Path(sys.argv[6]) / "curves.csv", "w") as f:
        print("time,site,way,place,voice", *(f"{x:.2f}" for x in voices.LAG[show]), sep=",", file=f)
        for i, place in sorted(read):
            key = R["time"][i], R["site"][i], R["way"][i]
            print(f"{key[0]:.10g}", key[1], f"{key[2]:.3f}", place, f"{R['voice' + place][i]:.3f}", *(f"{x:.1f}" for x in curves[key]["ABC".index(place)][show]), sep=",", file=f)
    print(len(use), "whale-minutes wanted,", len(got), "written; files with most of them:", *(f"{n[:20]} {k}" for n, k in cases.most_common(8)))
    _, s, i, j = clearest
    A, B = (curves[R["time"][k], R["site"][k], R["way"][k]] for k in (i, j))
    near, other = "AB".index(s), 1 - "AB".index(s)
    name = f"{R['time'][i]:.10g} {s}"
    np.savetxt(Path(sys.argv[6]) / "example.csv", np.c_[voices.LAG, A[near], B[near], A[other], B[other]], "%.2f", ",", comments="",
               header=f"lag,near {R['way'][i]:.0f},near {R['way'][j]:.0f},far {R['way'][i]:.0f},far {R['way'][j]:.0f}")
    print("example:", name, *(f"way {R['way'][k]:.1f} voices A {R['voiceA'][k]:.3f} B {R['voiceB'][k]:.3f} C {R['voiceC'][k]:.3f};" for k in (i, j)))
