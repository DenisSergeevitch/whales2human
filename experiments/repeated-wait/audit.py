"""Recount the T-411 cases from waveforms without loading analyze.py."""
import argparse
import ast
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import median, mean

import numpy as np
from scipy import ndimage, signal, spatial
import soundfile as sf

FS = 50000


def check(path):
    names = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    expected = {name: h for h, name in (line.split() for line in names)}
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected[path.name]


def detect(path, fourth=False):
    """Direct-form filter, time-domain energy, spectral ratio at local peaks."""
    check(path)
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        step = rate//FS
        cols = [0] if fourth else ([1, 2, 3] if f.channels == 4 else [0, 1, 2])
        b, a = signal.butter(4, [8000/rate, 40000/rate], "band")
        zi = np.zeros((8, len(cols)))
        raw = np.empty((len(cols), len(f)//step), np.float32)
        for i, block in enumerate(f.blocks(blocksize=rate)):
            y, zi = signal.lfilter(b, a, block[:, cols], axis=0, zi=zi)
            raw[:, i*FS:i*FS+len(y)//step] = y[:len(y)//step*step:step].T
    width, factor = (150, 2.3) if fourth else (1000, 3)
    channels = []
    for x in raw:
        rms = np.convolve(np.square(x, dtype=float), np.ones(25)/25, "same")
        np.sqrt(rms, out=rms)
        background = np.median(rms[:len(x)//FS*FS].reshape(-1, FS), axis=1)
        ix = np.where(ndimage.maximum_filter(rms, 2*width+1) == rms)[0]
        ix = ix[(ix >= FS+width) & (ix < len(x)-width)]
        prev = background[(ix-13)//FS-1]
        ix = ix[(prev > 0) & (rms[ix] >= factor*prev)]
        ix = ix[np.diff(ix, prepend=-FS) > width]
        windows = np.lib.stride_tricks.sliding_window_view(x, 256)
        power = abs(np.fft.fft(windows[ix-80].astype(float)))**2
        keep = power[:, 20:50].sum(1) > 10**0.2*power[:, 50:100].sum(1)
        channels.append(ix[keep].tolist())
        del rms
    return channels, raw.shape[1]


def near(values, t, radius):
    return values[bisect_left(values, t-radius):bisect_right(values, t+radius)]


def rebuild(ch, length, buoy):
    u, v, w = (10100, 6650, 7400) if buoy else (11050, 10000, 10350)
    nodes = [(t, x, y) for t in ch[0]
             for x, y in product(near(ch[1], t, u), near(ch[2], t, v))
             if abs(y-x) <= w]
    stats = Counter(triples=len(nodes))
    # A range query in time and the two delay coordinates replaces delay bins.
    coords = [(t, (x-t)*1000, (y-t)*1000) for t, x, y in nodes]
    edges = spatial.cKDTree(np.array(coords).reshape(-1, 3)).query_pairs(
        100000, p=np.inf, output_type="ndarray")
    nxt, back = {}, {}
    for i, j in edges.tolist():
        if nodes[i][0] != nodes[j][0]:
            nxt[i] = min(j, nxt.get(i, j))
            back[j] = max(i, back.get(j, i))
    owner, clash, runs, roots = {}, {}, {}, {}
    for i, p in enumerate(nodes):
        j = back.get(i)
        parent = j if j is not None and nxt[j] == i else None
        roots[i] = roots.get(parent, i)
        seq = runs.get(parent, ())[-3:] + (i,)
        runs[i] = seq
        if len(seq) == 4:
            stats["four"] += 1
            for k in seq:
                for key in enumerate(nodes[k]):
                    if owner.setdefault(key, k) != k:
                        clash.setdefault(key, p[0])

    def clear(seq, time):
        return all(clash.get(key, length) > time for q in seq for key in enumerate(q))

    def separate(a, b):
        return all(set(col).isdisjoint(other) for col, other in zip(zip(*a), zip(*b)))

    def delays(p):
        return p[1]-p[0], p[2]-p[0]

    good = {}
    for i, seq in runs.items():
        h = tuple(nodes[k] for k in seq)
        if len(h) != 4 or not clear(h, nodes[i][0]):
            continue
        lo, m, hi = sorted(y[0]-x[0] for x, y in zip(h, h[1:]))
        if lo >= 17500 and hi <= 75000 and 17*m <= 20*lo and 20*hi <= 23*m:
            good[i] = h
    stats["regular"] = len(good)
    cases = []
    for i, b in good.items():
        t = b[-1][0]
        if t+112500 >= length:
            continue
        for j, a in good.items():
            now = a[-1][0]
            if not (b[-2][0] < a[-2][0] < t < now):
                continue
            if now+12500 >= min(2*t-b[-2][0], now+t-a[-2][0]):
                continue
            if not clear(b, now) or not separate(a, b):
                continue
            if any(max(abs(x-y) for x, y in zip(delays(p), delays(q))) < 1000
                   for p, q in product(a, b)):
                continue
            lags = sorted(q[0]-p[0] for p, q in product(a, b))
            if any(y-x <= 400 for x, y in zip(lags, lags[2:])):
                continue
            k = nxt.get(i)
            r = nodes[k] if k is not None else ()
            if not r:
                status = "missing"
            elif r[0] <= now+12500:
                status = "early"
            elif back[k] != i or not clear(b+(r,), r[0]) or not separate(a, [r]):
                status = "disputed"
            else:
                status = "scored"
            cases.append((status, nodes[roots[j]], nodes[roots[i]], *a, *b, r))
            break
    return stats, cases


def read_log(log):
    files, rows = {}, defaultdict(list)
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if " peaks " in line:
            f, _, x, y, z, counts = line.split(maxsplit=5)
            files[f] = ([int(x), int(y), int(z)], Counter(ast.literal_eval(counts)))
        if line.startswith("case\t"):
            _, f, status, *fields = line.split("\t")
            triples = [tuple(map(int, t.split(","))) if t != "-" else () for t in fields[:11]]
            rows[f].append((status, *triples))
    return files, rows


def recount(root, log):
    files, rows = read_log(log)
    assert files, "Expected the text output of analyze.py --details"
    dates = defaultdict(list)
    for name, (counts, expected) in files.items():
        ch, length = detect(root/name)
        assert list(map(len, ch)) == counts, (name, list(map(len, ch)), counts)
        stats, cases = rebuild(ch, length, name.endswith(".wav"))
        for k in ("triples", "four", "regular"):
            assert stats[k] == expected[k], (name, k, stats[k], expected[k])
        assert len(cases) == expected["prefix"] and cases == rows[name], name
        # Reconstruct each decision from peaks fully available at issue.
        # Reserve 20 ms for local maxima and 12 samples for the RMS.
        for _, *chosen, _candidate in cases:
            last = chosen[5][0]+12500-1012
            prefix = [c[:bisect_right(c, last)] for c in ch]
            _, visible = rebuild(prefix, length, name.endswith(".wav"))
            assert any(row[1:-1] == tuple(chosen) for row in visible), (name, last)
        errors = []
        for status, *marks in cases:
            if status == "scored":
                a0, a1 = marks[4][0], marks[5][0]
                b1, b0, r = (p[0] for p in marks[-3:])
                assert min(r, 2*b0-b1, a1+b0-a0) > a1+12500
                errors.append([abs(2*b0-b1-r)/50, abs(a1+b0-a0-r)/50])
        print(name, "matched", len(cases), "scored", len(errors), end=" ")
        if errors:
            day = list(map(mean, zip(*errors)))
            print(*day)
            if name[:10] not in ("2023-12-19", "2023-12-21"):
                dates[name[:10]].extend(errors)
        else:
            print()
    # Report the two held-out samples separately even from a combined log.
    survey = {"2023-12-18", "2023-12-22", "2023-12-29", "2024-01-02", "2024-01-04", "2024-01-11"}
    for label, days in [("transfer", sorted(dates.keys()-survey)),
                        ("survey", sorted(dates.keys() & survey))]:
        averages = [list(map(mean, zip(*dates[d]))) for d in days]
        if days:
            print(label, "scores", sum(len(dates[d]) for d in days), "dates", len(days),
                  "with >=10", sum(len(dates[d]) >= 10 for d in days),
                  "MAE", *map(mean, zip(*averages)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    recount(args.root, args.log)
