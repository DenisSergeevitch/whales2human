"""Arriving and leaving: which surface window of the wearer's dive cycle does each own coda fall in?

Usage: python3 -I experiments/arrive-leave/windows.py RETAG_CSV S06_DIR [--counts]

Reads the S19A table (retag.csv, SHA-256 17b37605...) and the S06 records through tools/s06.py
with the repairs `faults,end`. Every rule here is written out in plan.md. --counts prints only how many
own codas fall in each window class per unit and tag; it prints no coda types.
"""
import collections
import csv
import glob
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import s06  # noqa: E402

SMOOTH = 5.0      # s, centred running mean of depth (as F04)
SURF = 10.0       # m, a dive is a run of smoothed depth deeper than this
FORAGE = 300.0    # m, a foraging dive reaches at least this
W = 300.0         # s, length of the arriving and the leaving window
CALL_MAX = 20.0   # m, smoothed depth at the coda start must be at most this
DUP_ICI = 0.003   # s, double-credit rule copied from experiments/way-down/score.py (T-1947)
DUP_OFF = 3.0     # s
DEV_UNIT = "A"
ANY = "--any" in sys.argv  # count codas of every caller, not only the wearer's own


def read_codas(path):
    """Own codas (Focal = 1) by tag: (start s, type, unit, name, date, nclicks, ICIs)."""
    calls = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        r = csv.DictReader(f)
        for x in r:
            if x["Focal"] != "1.0" and not ANY:
                continue
            ici = np.array([float(x[f"ICI{i}"] or 0) for i in range(1, 13)])
            calls[x["Tag"][2:]].append((float(x["TsTo"]), x["guy_coda_type"], x["Unit"], x["Name"], x["Date"],
                                        int(float(x["nClicks"])), ici))
    return calls


def doubles(calls):
    """Codas credited to their own wearer by two tags of one day, under one consistent offset (T-1947 rule)."""
    out = set()
    for a in calls:
        for b in calls:
            if a < b and a[:-1] == b[:-1]:
                m = [(i, j, y[0] - x[0]) for i, x in enumerate(calls[a]) for j, y in enumerate(calls[b])
                     if x[5] == y[5] and np.abs(x[6] - y[6]).max() < DUP_ICI]
                if m:
                    o = np.array([d for *_, d in m])
                    best = max(o, key=lambda d: (np.abs(o - d) < DUP_OFF).sum())
                    if (np.abs(o - best) < DUP_OFF).sum() >= 3:
                        for i, j, d in m:
                            if abs(d - best) < DUP_OFF:
                                out |= {(a, i), (b, j)}
    return out


def depth_record(folder, tag):
    f = glob.glob(os.path.join(folder, f"sw??_{tag}prh*.mat"))
    if len(f) != 1:
        return None
    m = s06.loadmat(f[0], repair=("faults", "end"), variable_names=["p", "fs"])
    fs = float(np.ravel(m["fs"])[0])
    z = np.nan_to_num(np.ravel(m["p"]).astype(float))
    k = max(1, int(round(SMOOTH * fs)))
    zs = np.convolve(z, np.ones(k) / k, mode="same")
    return fs, zs


def cycle(fs, zs):
    """Foraging dives as (first deep sample, first surface sample after), in samples."""
    deep = zs > SURF
    edge = np.diff(np.r_[0, deep.astype(int), 0])
    starts, ends = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
    return [(s, e) for s, e in zip(starts, ends) if zs[s:e].max() >= FORAGE and s > 0 and e < len(zs)]


def classify(t, fs, n, dives):
    """'arrive', 'leave', 'middle', 'both' or None for a time t (s)."""
    T = n / fs
    for k, (s, e) in enumerate(dives):
        if s / fs <= t < e / fs:
            return None  # inside a foraging dive
    tags = set()
    prev = [e / fs for s, e in dives if e / fs <= t]
    nxt = [s / fs for s, e in dives if s / fs > t]
    a = max(prev) if prev else None
    b = min(nxt) if nxt else None
    if a is not None and t < a + W and a + W <= T:
        tags.add("arrive")
    if b is not None and t >= b - W and b - W >= 0:
        tags.add("leave")
    if len(tags) == 2:
        return "both"
    if tags:
        return tags.pop()
    if a is not None and b is not None and t >= a + W and t < b - W:
        return "middle"
    return None


def rows(retag, folder):
    calls = read_codas(retag)
    dup = doubles(calls)
    out = []
    for tag in sorted(calls):
        rec = depth_record(folder, tag)
        if rec is None:
            continue
        fs, zs = rec
        dives = cycle(fs, zs)
        for i, (t, typ, unit, name, date, nc, ici) in enumerate(calls[tag]):
            j = int(t * fs)
            if (tag, i) in dup or j >= len(zs):
                continue
            c = classify(t, fs, len(zs), dives)
            if c is None or zs[j] > CALL_MAX:
                continue
            nxt = [s / fs for s, e in dives if s / fs > t]
            out.append(dict(tag=tag, unit=unit, name=name, date=date, t=t, type=typ, depth=float(zs[j]), cls=c,
                            to_dive=(min(nxt) - t) if nxt else np.nan, nclicks=nc, ici=ici))
    return out, len(dup)


def stays(fs, zs, dives):
    """Surface stays between foraging dives or record edges: (start s, end s, open_start, open_end)."""
    T = len(zs) / fs
    cuts = [(0.0, True)] + [(e / fs, False) for s, e in dives]
    ends = [(s / fs, False) for s, e in dives] + [(T, True)]
    return [(a, b, oa, ob) for (a, oa), (b, ob) in zip(cuts, ends) if b > a]


SHORT, LONG = 15 * 60.0, 30 * 60.0   # s


def stay_rows(retag, folder):
    calls = read_codas(retag)
    dup = doubles(calls)
    out = []
    for tag in sorted(calls):
        rec = depth_record(folder, tag)
        if rec is None:
            continue
        fs, zs = rec
        dives = cycle(fs, zs)
        S = stays(fs, zs, dives)
        for i, (t, typ, unit, name, date, nc, ici) in enumerate(calls[tag]):
            j = int(t * fs)
            if (tag, i) in dup or j >= len(zs) or zs[j] > CALL_MAX:
                continue
            hit = [x for x in S if x[0] <= t < x[1]]
            if not hit:
                continue
            a, b, oa, ob = hit[0]
            L = b - a
            if not oa and not ob and L < SHORT:
                c = "short"
            elif L >= LONG:
                c = "long"
            else:
                c = None
            if c is None:
                continue
            out.append(dict(tag=tag, unit=unit, name=name, date=date, t=t, type=typ, depth=float(zs[j]), cls=c,
                            stay=(tag, round(a)), since=t - a, until=b - t, nclicks=nc, ici=ici))
    return out, len(dup)


if __name__ == "__main__" and "--stay-counts" in sys.argv:
    R, nd = stay_rows(sys.argv[1], sys.argv[2])
    print(f"{len(R)} own codas at <= {CALL_MAX:.0f} m in a short (<15 min, closed) or long (>=30 min) surface stay")
    cnt = collections.Counter((r["unit"], r["tag"], r["name"], r["cls"]) for r in R)
    st = collections.Counter(k[:4] for k in {(r["unit"], r["tag"], r["name"], r["cls"], r["stay"]) for r in R})
    print("unit tag  name      codas short long | stays short long")
    for k in sorted({k[:3] for k in cnt}):
        print(f"{k[0]:4} {k[1]:5} {k[2]:9} {cnt[k + ('short',)]:6} {cnt[k + ('long',)]:5} | {st[k + ('short',)]:5} {st[k + ('long',)]:4}")
    sys.exit()

if __name__ == "__main__":
    R, nd = rows(sys.argv[1], sys.argv[2])
    if "--counts" in sys.argv:
        print(f"{nd} own codas credited by two tags left out; {len(R)} own codas at <= {CALL_MAX:.0f} m in a window class")
        cnt = collections.Counter((r["unit"], r["tag"], r["name"], r["cls"]) for r in R)
        keys = sorted({k[:3] for k in cnt})
        print("unit tag  name      arrive leave middle both")
        for k in keys:
            print(f"{k[0]:4} {k[1]:5} {k[2]:9} " + " ".join(f"{cnt[k + (c,)]:6}" for c in ("arrive", "leave", "middle", "both")))
