"""How rough is the ruler of the next-minute tests? Readings of the same whale-minute by two recorders, and by two halves of its clicks. plan.md has every rule.

    python extract.py both CLICKS both.csv.gz         one line for each whale-minute heard on both recorders
    python extract.py halves CLICKS halves.csv.gz     one line for each whale-minute of a paced track (1.5 MB, kept outside the repository)
    python extract.py count CLICKS                    numbers of lines only, no value is printed

CLICKS is a folder with the Parquet files of https://github.com/lemonleks/whales2human/releases/tag/whale-minutes (T-2986). Needs numpy and pyarrow."""
import csv
import datetime as dt
import gzip
import io
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WM = HERE.parent / "whale-minutes"
ONE, TWO = "BLE2018-384", "BLE2019-705"
DAYS = "20191028", "20191127"                   # both stood at Blake Escarpment
LATE = 49.0, 53.0                               # s by which the clock of AMAR384 is ahead
KINDS = "pace", "bearing", "height", "loud", "count"
FULL, HALF = 8, 4                               # clicks a reading needs, whole and half
STEADY, STEADY_HALF = 5, 3                      # steady intervals it needs, whole and half


def begin(name):
    return dt.datetime.strptime(name + "+0000", "%Y%m%dT%H%M%SZ%z").timestamp()


def number(x):
    return float(x) if x not in ("", None) else np.nan


def rows(folder, recorder):
    with gzip.open(WM / folder / f"{recorder}.csv.gz", "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def paced(recorder):
    """tracks that the next-minute tests use, with their rule: {(recording, whale)}"""
    with open(WM / "days.csv", encoding="utf-8", newline="") as f:
        kind = {r["day"]: r["kind"] for r in csv.DictReader(f) if r["recorder"] == recorder}
    fit = {r["recording"]: number(r["fit"]) for r in rows("recordings", recorder)}
    keep = set()
    for r in rows("whales", recorder):
        double = recorder in ("VAC2018-510", "VAC2019-510") and number(r["interval"]) >= 1.4 and number(r["low"]) >= 0.9
        if kind.get(r["recording"][:8], "") != "other" and fit.get(r["recording"], np.nan) >= 70 and not double \
                and 0.5 <= number(r["uneven"]) < 10 and number(r["steady"]) >= 60:
            keep.add((r["recording"], int(r["whale"])))
    return keep


def table(recorder):
    """what the published minute table says: {(recording, whale): {minute: (log pace, bearing, height, loud, log of clicks + 1)}}"""
    out = defaultdict(dict)
    for r in rows("minutes", recorder):
        v = number(r["interval"]), number(r["bearing"]), number(r["height"]), number(r["loud"]), number(r["clicks"])
        out[r["recording"], int(r["whale"])][int(r["minute"])] = (np.log(v[0]), v[1], v[2], v[3], np.log(v[4] + 1))
    return out


def clicks(folder, recorder, days=None):
    """direct clicks of each track in order of time: {(recording, whale): (second, bearing, height, loud)}"""
    import pyarrow.parquet as pq

    part = [("whale", ">=", 0), ("echo", "==", False)] + ([("recording", ">=", days[0]), ("recording", "<", days[1])] if days else [])
    x = pq.read_table(Path(folder) / f"{recorder}.parquet", columns=["recording", "whale", "second", "bearing", "height", "loud"], filters=part)
    name = x["recording"].combine_chunks().dictionary_encode() if x["recording"].type == "string" else x["recording"].unify_dictionaries().combine_chunks()
    names, code = name.dictionary.to_pylist(), name.indices.to_numpy()
    whale, *v = (x[c].to_numpy() for c in ("whale", "second", "bearing", "height", "loud"))
    o = np.lexsort((v[0], whale, code))
    code, whale, v = code[o], whale[o], [q[o].astype(float) for q in v]
    cut = np.flatnonzero(np.r_[True, (np.diff(code) != 0) | (np.diff(whale) != 0), True])
    return {(names[code[a]], int(whale[a])): tuple(q[a:b] for q in v) for a, b in zip(cut[:-1], cut[1:])}


def steady(t):
    """steady intervals and when they end: it and the one before last 0.35 to 2 s and differ by less than 20% of the later one"""
    i = np.diff(t)
    ok = (i > .35) & (i < 2)
    k = ok[1:] & ok[:-1] & (abs(np.diff(i)) < .2 * i[1:])
    return i[1:][k], t[2:][k]


def middle_bearing(b):
    """middle value of bearings, worked out round their mean direction"""
    c = np.degrees(np.angle(np.exp(1j * np.radians(b)).mean()))
    return (c + np.median((b - c + 180) % 360 - 180) + 180) % 360 - 180


def reading(x, a):
    """the five values of the 60 s from a, from the clicks of a track. Nothing if the 60 s are not wholly between its first and last click"""
    t, b, h, s = x
    if a < t[0] or a + 60 > t[-1]:
        return (np.nan,) * 5
    k = slice(*np.searchsorted(t, [a, a + 60]))
    i, end = steady(t)
    i = i[(end >= a) & (end < a + 60)]
    n = len(t[k])
    some = n >= FULL
    return (np.log(np.median(i)) if len(i) >= STEADY else np.nan, middle_bearing(b[k]) if some else np.nan,
            np.median(h[k]) if some else np.nan, np.median(s[k]) if some else np.nan, np.log(n + 1))


def one_delay(a, b):
    """clicks of both within 12 ms at the best delay, and that delay. None if fewer than 12, or if another delay more than 0.1 s off has over half as many"""
    d = (a[:, None] - b[None]).ravel()
    d = np.sort(d[(d > LATE[0]) & (d < LATE[1])])
    if len(d) < 12:
        return None
    n = np.searchsorted(d, d + .012) - np.arange(len(d))
    i = n.argmax()
    return (int(n[i]), float(np.median(d[i:i + n[i]]))) if n[i] >= 12 and n[i] >= 2 * n[abs(d - d[i]) > .1].max(initial=0) else None


def same_whales(A, B):
    """tracks of both recorders that are one whale: most common clicks first, each track once. Rule of T-5544"""
    found = []
    by = defaultdict(list)
    for j in B:
        by[j[0]].append(j)
    for i in A:
        for name, tracks in by.items():
            if abs(begin(i[0]) - begin(name)) < 1200:
                for j in tracks:
                    if q := one_delay(A[i][0] + begin(i[0]), B[j][0] + begin(j[0])):
                        found.append((i[0], j[0], q[0], i, j, q[1]))
    out, used = [], set()
    for i0, j0 in sorted({f[:2] for f in found}):
        taken = set()
        for _, _, n, i, j, s in sorted((f for f in found if f[:2] == (i0, j0)), key=lambda f: (-f[2], f[3], f[4])):
            if i not in taken and ("other", j) not in taken:
                taken |= {i, ("other", j)}
                out.append((i, j, s))
    return out


def both(folder):
    """for each matched whale and each way round: the published value of a minute by the one recorder, and the reading of the same 60 s by the other"""
    X = {r: clicks(folder, r, DAYS) for r in (ONE, TWO)}
    T = {r: table(r) for r in (ONE, TWO)}
    P = {r: paced(r) for r in (ONE, TWO)}
    pairs, out = same_whales(X[ONE], X[TWO]), []
    for i, j, s in pairs:
        for own, other, a, b, lead in ((ONE, TWO, i, j, s), (TWO, ONE, j, i, -s)):
            for m, v in sorted(T[own][a].items()):
                w = reading(X[other][b], 60 * m + begin(a[0]) - lead - begin(b[0]))
                out.append([own, *a, *b, m, int(a in P[own]), *v, *w])
    return pairs, out


def halves_of(job):
    """for each whale-minute of a paced track: two readings, from every other click and from the clicks between them"""
    folder, recorder = job
    X, T, out = clicks(folder, recorder), table(recorder), []
    for key in sorted(paced(recorder)):
        if key not in X:
            continue
        t, *v = X[key]
        i, end = steady(t)
        for m in sorted(T[key]):
            k = slice(*np.searchsorted(t, [60 * m, 60 * m + 60]))
            q = i[slice(*np.searchsorted(end, [60 * m, 60 * m + 60]))]
            n = len(t[k])
            line = [np.log(np.median(q[z::2])) if len(q) >= 2 * STEADY_HALF else np.nan for z in (0, 1)]
            for c, middle in zip(v, (middle_bearing, np.median, np.median)):
                line += [middle(c[k][z::2]) if n >= 2 * HALF else np.nan for z in (0, 1)]
            if np.isfinite(line).any():
                out.append([recorder, *key, m, *line])
    return out


def halves(folder, jobs=6):
    names = sorted(p.name[:-7] for p in (WM / "whales").glob("*.csv.gz"))
    with Pool(jobs) as pool:
        return [r for part in pool.imap(halves_of, [(folder, n) for n in names]) for r in part]


def write(path, header, lines):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(header)
    w.writerows([[("" if not np.isfinite(x) else f"{x + 0.0:.4f}") if isinstance(x, float) else x for x in line] for line in lines])
    Path(path).write_bytes(gzip.compress(s.getvalue().encode(), 9, mtime=0))


BOTH = ["own", "recording", "whale", "other_recording", "other_whale", "minute", "paced"] + [f"{k}_{w}" for w in ("table", "other") for k in KINDS]
HALVES = ["recorder", "recording", "whale", "minute"] + [f"{k}_{z}" for k in KINDS[:4] for z in "ab"]

if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] in ("both", "count"):
        pairs, out = both(sys.argv[2])
        print(f"{len(pairs)} pairs of tracks on both recorders, {len({p[0][0][:8] for p in pairs})} days")
        for n, k in enumerate(KINDS):
            have = [r for r in out if r[6] and np.isfinite(r[7 + n]) and np.isfinite(r[12 + n])]
            print(f"  {k:8s}", len(have), "minutes of paced tracks with both values,", dict(Counter(r[0] for r in have)))
        if sys.argv[1] == "both":
            write(sys.argv[3], BOTH, [[float(x) if isinstance(x, (float, np.floating)) else x for x in r] for r in out])
    if sys.argv[1] in ("halves", "count"):
        out = halves(sys.argv[2])
        print(len(out), "whale-minutes with two halves")
        if sys.argv[1] == "halves":
            write(sys.argv[3], HALVES, [[float(x) if isinstance(x, (float, np.floating)) else x for x in r] for r in out])
