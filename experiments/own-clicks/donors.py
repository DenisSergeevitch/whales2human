#!/usr/bin/env python3
"""What made-up calls are built from: clean loud clicks of practice calls (donors.csv, the clicks themselves come from the public sound) and the loudness of real calls from
their first click to their last (contours.csv).

    python3 donors.py KEEP            fetches the clicks of donors.csv into KEEP/donors.pkl
    python3 donors.py choose KEEP     wrote donors.csv and contours.csv: from the calls that listen.py read on the two practice recorders
"""
import collections, csv, pathlib, pickle, sys
from multiprocessing import Pool
import numpy as np
from listen import files, sea

HERE = pathlib.Path(__file__).resolve().parent
BEFORE, AFTER = .001, .0085                       # s of sound before and after the peak of a click


def cut(a):
    """raw sound of the clicks of one call, its first sample 1 ms before the peak: (last two of the call or not, sound)"""
    (deployment, stem, call), T, D = a; w = sea(deployment); name, size = files(deployment)[stem]; x, t0 = w.sound(name, size, T[0] - .05, T[-1] + .12); o = []
    for t, d in zip(T, D):
        j = int(round((t - t0) * w.FS)); q = j - 60 + int(np.argmax(np.abs(x[max(0, j - 60):j + 61]))); c = x[q - int(BEFORE * w.FS):q + int(AFTER * w.FS)].astype("f4")
        if len(c) == int(BEFORE * w.FS) + int(AFTER * w.FS): o.append((d, c))
    return dict(deployment=deployment, call=f"{stem}@{T[0]:.2f}", clicks=o)


def fetch(keep):
    D = collections.OrderedDict()
    for r in csv.DictReader(open(HERE / "donors.csv")): D.setdefault((r["deployment"], r["file"], r["call"]), []).append((float(r["time"]), r["last"] == "1"))
    with Pool(3) as p: O = p.map(cut, [(k, [t for t, _ in v], [d for _, d in v]) for k, v in D.items()])
    pickle.dump(O, open(pathlib.Path(keep) / "donors.pkl", "wb")); print(len(O), "calls,", sum(len(o["clicks"]) for o in O), "clicks")


def choose(keep, most=20, each=3, clear=33.):
    """for each practice recorder up to 20 calls of nine clicks and more, at most 3 of one stretch, the loudest first: the clicks of 27 dB and more, .85 like the others, no other arrival within 12 ms.
    The last two clicks of a real call are less like the others than the rest, so they are taken as they are, if they have 24 dB and no other arrival within 12 ms, and marked as last.
    Contours: every such call of 33 dB and more, so loud that a faint first or last click is still heard: its first four and last six clicks against the middle of the call, dB"""
    from count import load
    C = [c for c in load(keep) if len(c["t"]) >= 9 and c["hue"] <= -7 and c["echo_of"] is None]; o = []; k = [("gulf" if c["file"][:3] == "dep" else "pacific", c["file"], f"{c['t'][0]:.2f}", *(f"{x:.1f}" for x in np.r_[c["db"][:4], c["db"][-6:]] - np.median(c["db"]))) for c in C if c["level"] >= clear]
    with open(HERE / "contours.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("sea stretch start first second third fourth sixth_last fifth_last fourth_last third_last last_but_one last".split()); w.writerows(sorted(k))
    print(len(k), "contours")
    for deployment in ("dep01_s6", "phr_a_04"):
        n = collections.Counter(); got = 0
        for c in sorted((c for c in C if c["file"].startswith(deployment)), key=lambda c: -c["level"]):
            a = np.array([x for x, l in c["around"] if l >= 18]); alone = [not ((np.abs(a - t) < .012) & (np.abs(a - t) > 3e-4)).any() for t in c["t"]]; m = len(c["t"])
            k = [i for i in range(m - 2) if c["db"][i] >= 27 and c["like"][i] >= .85 and alone[i]]; z = [i for i in (m - 2, m - 1) if c["db"][i] >= 24 and alone[i]]
            if len(k) < 6 or len(z) < 2 or n[c["file"]] >= each: continue
            n[c["file"]] += 1; got += 1; stem = "_".join(c["file"].split("_")[-3:-1]); o += [(deployment, stem, got, f"{c['t'][i]:.5f}", f"{c['db'][i]:.1f}", int(i in z)) for i in k[:30] + z]
            if got == most: break
    with open(HERE / "donors.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("deployment file call time level last".split()); w.writerows(o)
    print(len(o), "clicks of", len({x[:3] for x in o}), "calls")


if __name__ == "__main__": choose(sys.argv[2]) if sys.argv[1] == "choose" else fetch(sys.argv[1])
