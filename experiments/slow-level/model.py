"""Replay the Norwegian runs and enumerate earlier comparisons. Python 3.11+."""
import gzip
import struct
from hashlib import file_digest
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "transit-dive-boundaries"))
from score import tables

GROUPS = ["199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
          "244a 245a", "255b 255c", "259a 259b"]


# Adapted from @gulldan, #2648 intervals.py. Return names instead of indices.
OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def audit_columns(path):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Need OSF g698z experiment_clean.RData v1")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            yield data[pos : pos + size] if size >= 0 else b""
            pos += max(size, 0)

    n = 53567

    def vector(start, dtype):
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    names = list(strings(534988661 - base + 8, 17))
    assert names[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    assert names[8] == b"label_orig"
    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = list(strings(levels + 8, 44))
    assert tags[:4] == [b"sw05_196a", b"sw05_199a", b"sw05_199b", b"sw05_199c"]
    assert tags[28:30] == [b"sw19_241a", b"sw19_241b"]
    ids = vector(527381907, ">i4")
    t, utc, dur = [vector(start, ">f8") for start in (527596981, 528025525, 528454145)]
    labels = np.array(list(strings(528882689 - base + 8, n)))
    raw = np.array(list(strings(531172005 - base + 8, n)))
    return np.array(tags)[ids-1], t, utc, dur, labels, raw


def read(path):
    minutes = tables(path)
    names, t, utc, dur, labels, _ = audit_columns(path)
    audio, depths = {}, {}
    for tag in " ".join(GROUPS).split():
        name, = [n for n in set(names) if n.endswith(tag.encode())]
        mask = names == name
        offsets = (utc-t)[mask]
        zero = np.median(offsets)
        assert np.all(abs(offsets-zero) <= 1)
        x = np.rint((zero+t[mask])*1000).astype(np.int64)
        sc, rc = [], []
        for start, kind in zip(x.tolist(), labels[mask]):
            if kind == b"SC":
                sc.append(start)
            if kind == b"RC":
                rc.append(start)
        rc.sort()
        audio[tag] = int(x.min()), int(x.max()), sorted(sc), rc
        m = minutes[name.decode()][1] if name.decode() in minutes else []
        if len(m):
            assert np.all(np.diff(m[:, 0]) > 0)
            ok = abs(m[:, 2]-m[:, 0]-zero) <= 1
            depths[tag] = (np.rint((zero+m[:, 0])*1000).astype(np.int64),
                           np.where(ok, m[:, 1], np.nan), round(zero*1000))
        print("depth", tag, len(m))
    return audio, depths



def count(times, t):
    return bisect_left(times, t-2000)-bisect_left(times, t-62000)


def state(clock, z, i):
    if i < 5 or not np.isfinite(z[i-5:i+1]).all():
        return
    if np.max(abs(np.diff(clock[i-5:i+1])-60000)) > 100:
        return
    return [z[i], z[i]-z[i-1], z[i]-z[i-2], z[i]-z[i-5]]


def sample(audio, depths):
    rows = []
    for g, group in enumerate(GROUPS):
        lost = Counter()
        for a, b in permutations(group.split(), 2):
            if a not in depths or b not in depths:
                lost["directions missing depth"] += 1
                continue
            ca, za, _ = depths[a]
            cb, zb, _ = depths[b]
            lo, hi, slow, _ = audio[a]
            x, y, own, rc = audio[b]
            for i, t in enumerate(cb):
                lost["anchors"] += 1
                if not max(x, lo)+62000 <= t <= min(hi, y):
                    lost["span"] += 1
                    continue
                j = bisect_left(ca, t)-1
                u, v = state(ca, za, j), state(cb, zb, i)
                if not u or not v or t-ca[j] > 60100:
                    lost["history"] += 1
                    continue
                if (i+1 == len(cb) or abs(cb[i+1]-t-60000) > 100
                        or not np.isfinite(zb[i+1])):
                    lost["follow"] += 1
                    continue
                features = v+u+[count(own, t) > 0, count(rc, t) > 0]
                labels = [count(slow, t-shift) for shift in (0, -10000, 10000)]
                rows.append(((g, a, b, int(t)), features, zb[i+1]-zb[i], labels))
                lost["eligible"] += 1
        print("flow", g, dict(lost))
    return rows


def predict(rows):
    features = np.array([r[1] for r in rows]) / ([200, 30, 60, 120]*2+[1, 1])
    target = np.array([r[2] for r in rows])
    group = np.array([r[0][0] for r in rows])
    index = {r[0]: i for i, r in enumerate(rows)}
    prior = [index.get((*key[:3], key[3]-120000)) for key, *_ in rows]
    needed = {i for i, r in enumerate(rows) if any(r[3])}
    needed.update(prior[i] for i in list(needed) if prior[i] is not None)
    result = {}
    for i in sorted(needed):
        distance = ((features-features[i])**2).sum(axis=1)
        distance[group == group[i]] = np.inf
        nearest = np.argsort(distance, kind="stable")[:15]
        assert len(nearest) == 15 and np.isfinite(distance[nearest]).all()
        f = np.median(target[nearest])
        errors = abs(target[i]-np.array([f, .75*f, rows[i][1][1], 0]))
        result[i] = np.r_[errors, errors[0]-errors[1], abs(f)/4]
    return result, prior


def report(rows, result, prior):
    def show(label, values):
        if len(values):
            print(label, len(values), *("%.4f" % v for v in np.mean(values, axis=0)))

    for k, shift in enumerate((0, -10, 10)):
        pooled = defaultdict(list)
        print("shift", shift)
        for g in range(len(GROUPS)):
            sets = defaultdict(list)
            for i, (key, _, _, labels) in enumerate(rows):
                if key[0] != g or not labels[k]:
                    continue
                if labels[k] == 1:
                    sets["single"].append(result[i])
                else:
                    sets["repeat"].append(result[i])
                    if prior[i] is not None:
                        sets["common"].append(result[i])
                        sets["earlier"].append(result[prior[i]])
            for name, values in sorted(sets.items()):
                show(str(g)+" "+name, values)
            if len(sets) == 4:
                print("included", g)
                for name, values in sets.items():
                    pooled[name].append(np.mean(values, axis=0))
        for name, values in sorted(pooled.items()):
            show("equal "+name, values)
        gains = [v[4] for v in pooled["repeat"]]
        if len(gains) > 1:
            print("delete", *("%.4f" % np.mean(np.delete(gains, i)) for i in range(len(gains))))


if __name__ == "__main__":
    data = sample(*read(sys.argv[1]))
    report(data, *predict(data))
