"""Rebuild the selected neighborhood and gain diagnostic from S06 file 005."""

import csv
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from decimal import Decimal, getcontext
from itertools import combinations, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy import ndimage, signal
from scipy.io.wavfile import read

HERE = Path(__file__).resolve().parent
CH = (1, 5, 3, 4)
MS = 72
BAND = signal.butter(4, [2000, 20000], fs=288000, btype="bandpass", output="sos")
getcontext().prec = 70


def write(p, rows):
    with p.open("w", newline="") as f:
        out = csv.DictWriter(
            f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        out.writeheader()
        out.writerows(rows)


@dataclass(frozen=True)
class Mark:
    id: int
    track: int
    t: tuple

    def at(self, phone):
        return self.t[CH.index(phone)]


def marks():
    with (HERE / "picks.tsv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["file"] == "5" and r["group"] == "412,413"
        ]
    entries = [
        Mark(int(r["id"]), int(r["target"]), tuple(int(r[f"t{i}"]) for i in CH))
        for r in rows
    ]
    assert len(entries) == len({r.id for r in entries})
    return sorted(entries, key=lambda a: a.at(3))


def groups(rows):
    collect = []
    for track in sorted({r.track for r in rows}):
        clusters = []
        for r in sorted((p for p in rows if p.track == track), key=lambda p: p.at(3)):
            if not clusters or r.at(3) - clusters[-1][-1].at(3) > 5 * 72:
                clusters.append([])
            clusters[-1].append(r)
        collect.extend(clusters)
    return sorted(collect, key=lambda x: x[0].at(3))


def peaks(raw):
    x = signal.sosfiltfilt(BAND, raw.astype(float))[::4].copy()
    rms = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(x * x, 18)))
    p = signal.find_peaks(rms, height=8 * np.median(rms), distance=2 * MS)[0]
    p = p[(p > 100 * MS) & (p < len(x) - 100 * MS)]
    p += abs(x[p[:, None] + np.arange(-11, 12)]).argmax(axis=1) - 11
    v = x[p[:, None] + np.arange(-36, 37)]
    safe = abs((p + 36000) % 72000 - 36000) > 3 * MS
    safe &= (
        abs(raw[4 * p[:, None] + np.arange(-144, 145)].astype(int)).max(axis=1) < 32767
    )
    return p, v / np.linalg.norm(v, axis=1)[:, None], safe


def score(u, v):
    return float(abs(np.correlate(u, v, "full")[58:87]).max())


def link(a, b, reach, shift=0):
    edges = []
    for i, t in enumerate(a[0]):
        lo, hi = np.searchsorted(
            b[0], [t + (shift - reach) * MS, t + (shift + reach) * MS + 1]
        )
        for j in range(lo, hi):
            s = score(a[1][i], b[1][j])
            if s >= 0.75:
                edges.append((s, i, j))
    left, right = {}, {}
    for s, i, j in sorted(edges, reverse=True):
        left.setdefault(i, (j, s))
        right.setdefault(j, i)
    return {i: (j, s) for i, (j, s) in left.items() if right[j] == i}


def anchors(a, b, c):
    ab, ac = link(a, b, 18), link(a, c, 18)
    rows = []
    for i in sorted(ab.keys() & ac.keys()):
        j, u = ab[i]
        k, v = ac[i]
        q = score(b[1][j], c[1][k])
        if q >= 0.65 and a[2][i] and b[2][j] and c[2][k]:
            rows.append((i, j, k, int(a[0][i]), int(b[0][j]), int(c[0][k]), u, v, q))
    return rows


def matches(pk, rows, shift):
    a, b, c, z = pk
    xlink = link(a, z, 55, shift)
    ans = {}
    for idx, (i, j, k, t3, t4, t5, u, v, q) in enumerate(rows):
        if i not in xlink:
            continue
        m, s = xlink[i]
        h = score(z[1][m], b[1][j])
        l = score(z[1][m], c[1][k])
        if z[2][m] and min(h, l) >= 0.65:
            ans[idx] = (int(z[0][m]) - shift * MS, min(h, l, u, v, q, s))
    return ans


def rebuild(raw):
    pk = [peaks(raw[:, i - 1]) for i in (3, 4, 5, 1)]
    rows = anchors(*pk[:3])
    fourth = matches(pk, rows, 0)
    print("peaks on 3, 4, 5 and 1", [len(p[0]) for p in pk], "triples", len(rows))
    assert len(rows) == 521
    out = []
    for seed in (412, 413):
        t, x, y = rows[seed][3:6]
        z = fourth[seed][0]
        for j, (u, _) in fourth.items():
            w, v, k = rows[j][3:6]
            dt = w - t
            if j != seed and not 30 * MS <= abs(dt) <= 3000 * MS:
                continue
            if (
                max(abs(x + dt - v), abs(y + dt - k)) <= MS
                and abs(z + dt - u) <= 1.5 * MS
            ):
                out.append(Mark(j, seed, (u, k, w, v)))
    with (HERE / "picks.tsv").open() as stream:
        for record in csv.DictReader(stream, delimiter="\t"):
            idx = int(record["id"])
            assert abs(float(record["edge"]) - fourth[idx][1]) < 1e-6
    return sorted(out, key=lambda a: a.at(3))


DIGEST = "b65e2d6d1f6a0843ae5468ffd51dbdf53b8875653964875cbec7d43c2d3d218f"


def raw5(folder):
    files = list(folder.glob("mergedwav_*deployment1_file005__20180413_190142.wav"))
    if len(files) != 1:
        raise ValueError("Need the original file 005")
    with files[0].open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == DIGEST
    fs, data = read(files[0], mmap=True)
    assert fs == 288000 and data.shape == (60 * fs, 5)
    return data


def snippet(x, t):
    s = x[t - 144 : t + 145]
    return s / np.linalg.norm(s)


def align(a, b):
    cc = np.correlate(a, b, mode="full")[230:347]
    k = int(np.argmax(abs(cc)))
    return float(cc[k]), k - 58


def channel_arrays(raw):
    # Filter entire channels; keep just the excerpt [42,49) for comparisons.
    band = signal.butter(4, [2000, 20000], fs=288000, btype="bandpass", output="sos")
    data = {}
    for c in CH:
        x = signal.sosfiltfilt(band, raw[:, c - 1].astype(float))
        data[c] = x[42 * 288000 : 49 * 288000].copy()

    return data


def locate(row, c):
    return 4 * row.at(c) - 42 * 288000


def checks(data, rows):
    taken = []
    audit = []
    for r in rows:
        signed, lags = {}, {}
        waves = {i: snippet(data[i], locate(r, i)) for i in CH}
        for i, j in combinations(CH, 2):
            signed[i, j], lags[i, j] = align(waves[i], waves[j])
        triangles = list(combinations(CH, 3))
        bad = sum(
            signed[i, j] * signed[j, k] * signed[i, k] < 0 for i, j, k in triangles
        )
        worst = max(abs(lags[i, j] + lags[j, k] - lags[i, k]) for i, j, k in triangles)
        weak = min(map(abs, signed.values()))
        passed = weak >= 0.75 and bad == 0 and worst <= 3
        if passed:
            taken.append(r)
        audit.append(
            dict(
                id=r.id,
                track=r.track,
                min_abs=f"{weak:.7f}",
                sign_errors=bad,
                cycle=worst,
                keep=int(passed),
                **{f"r{i}{j}": f"{v:.7f}" for (i, j), v in signed.items()},
            )
        )
    return taken, audit


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def axpy(x, u, v):
    return [x * i + j for i, j in zip(u, v, strict=True)]


def dist(a, b):
    u = sub(a, b)
    return dot(u, u).sqrt()


def det(m):
    return sum(
        m[0][i]
        * (
            m[1][(i + 1) % 3] * m[2][(i + 2) % 3]
            - m[2][(i + 1) % 3] * m[1][(i + 2) % 3]
        )
        for i in range(3)
    )


def other(rx, q, line):
    """Write p=q+s*u where s is the unknown common range shift."""
    d = [dist(q, r) for r in rx]
    m = [sub(r, rx[0]) for r in rx[1:]]
    if line:
        u = m[0]
        foot = axpy(dot(sub(q, rx[0]), u) / dot(u, u), u, rx[0])
        return axpy(2, foot, [-x for x in q]), Decimal(0)
    rhs = [d[0] - x for x in d[1:]]
    u = []
    for j in range(3):
        t = [row.copy() for row in m]
        for i in range(3):
            t[i][j] = rhs[i]
        u.append(det(t) / det(m))
    s = 2 * (d[0] - dot(u, sub(q, rx[0]))) / (dot(u, u) - 1)
    return axpy(s, u, q), s


def db(x):
    return 20 * math.log10(x)


def expected():
    entries = json.loads((HERE / "cases.json").read_text(), parse_float=Decimal)
    result = []
    for name in ("mid", "spread", "line", "near"):
        v = entries[name]
        rx = v["receiver"]
        x, y, z = v["xyz"]
        q = [x, y, -z]
        p, _shift = other(rx, q, name == "line")
        a = [math.dist(r, q) for r in rx]
        b = [math.dist(r, v["xyz"]) for r in rx]
        alt = [math.dist(r, p) for r in rx] if p[2] > 0 else None
        for i, ch in enumerate(CH[1:], 1):
            one = db(a[0] / a[i] * b[i] / b[0])
            two = db(alt[0] / alt[i] * b[i] / b[0]) if alt else None
            result.append(
                {
                    "name": name,
                    "phone": ch,
                    "one": f"{one:.7f}",
                    "two": "na" if two is None else f"{two:.7f}",
                    "difference": "na" if two is None else f"{two - one:.7f}",
                }
            )
    return result


def loudness(voltage, row, ch, half):
    t = locate(row, ch)
    block = voltage[t - half - 29 : t + half + 30]
    length = 2 * half + 1
    ratios = np.sqrt(
        np.correlate(block * block, np.ones(length), mode="valid") / length
    )
    back = voltage[t - 14 * 288 - 144 : t - 4 * 288 - 144].reshape((10, 288))
    bg = float(np.median(np.sqrt(np.mean(back * back, axis=1))))
    return db(ratios[29]), db(ratios.min()), db(ratios.max()), db(ratios[29] / bg)


def summaries(rows, rms, ch):
    by_key = {}
    for r in rows:
        a, b = rms[r.id, ch], rms[r.id, 1]
        by_key[r.id] = (a[0] - b[0], a[1] - b[2], a[2] - b[1], min(a[3], b[3]))
    a, b = [[by_key[r.id] for r in rows if r.track == j] for j in (412, 413)]

    def val(x, j):
        return median(v[j] for v in x)

    return (
        val(a, 0) - val(b, 0),
        val(a, 1) - val(b, 2),
        val(a, 2) - val(b, 1),
        *[
            z
            for v in (a, b)
            for z in (min(q[0] for q in v), val(v, 0), max(q[0] for q in v))
        ],
        min(v[3] for v in a + b),
    )


def run(folder, dest):
    raw = raw5(folder)
    channel = raw[42 * 288000 : 49 * 288000, 1]
    print(
        "channel 2 [42,49) samples,nonzero,distinct,min,max",
        len(channel),
        np.count_nonzero(channel),
        len(np.unique(channel)),
        channel.min(),
        channel.max(),
    )
    assert not np.count_nonzero(channel)
    rows = rebuild(raw)
    assert rows == marks()
    taken, audit = checks(channel_arrays(raw), rows)
    assert len(taken) == len(rows) == 21
    write(dest / "coherent.tsv", audit)
    for ch in CH[1:]:
        a, b = [[r.at(1) - r.at(ch) for r in rows if r.track == j] for j in (412, 413)]
        print(
            "phone",
            ch,
            "A,B leads min,max /ticks",
            min(a),
            max(a),
            min(b),
            max(b),
            "separation lower bound after 2W",
            (min(b) - max(a) - 720) / 72,
        )
    pred, runs, detail = expected(), [], []
    write(dest / "expected.tsv", pred)
    for v in pred:
        print(*v.values())
    first = tuple(grp[0] for grp in groups(rows))
    variants = [
        *product(*groups(rows)),
        *(tuple(r for r in first if r != s) for s in first),
    ]
    for low, high in ((2, 20), (2, 5), (5, 10), (10, 20)):
        sos = signal.butter(
            4, [low * 1000, high * 1000], fs=288000, btype="bandpass", output="sos"
        )
        cache = {}
        for ch in CH:
            sig = signal.sosfiltfilt(sos, raw[:, ch - 1].astype(float))[
                42 * 288000 : 49 * 288000
            ].copy()
            for h in (144, 288):
                for r in rows:
                    cache[h, r.id, ch] = loudness(sig, r, ch, h)
        for h in (144, 288):
            d = {(r.id, ch): cache[h, r.id, ch] for r in rows for ch in CH}
            for ch in CH[1:]:
                out = np.array([summaries(sample, d, ch) for sample in variants])
                base = {"band": f"{low}-{high}", "samples": 2 * h + 1, "phone": ch}
                metrics = [
                    *out[0],
                    min(out[:16, 0]),
                    max(out[:16, 0]),
                    min(out[16:, 0]),
                    max(out[16:, 0]),
                    min(out[:, 1]),
                    max(out[:, 2]),
                ]
                names = [
                    "delta",
                    "low",
                    "high",
                    "a_min",
                    "a_med",
                    "a_max",
                    "b_min",
                    "b_med",
                    "b_max",
                    "bg_min",
                    "alt_min",
                    "alt_max",
                    "omit_min",
                    "omit_max",
                    "worst_low",
                    "worst_high",
                ]
                runs.append(
                    dict(
                        **base,
                        **{k: f"{v:.7f}" for k, v in zip(names, metrics, strict=True)},
                    )
                )
                if h == 144 and low == 2 and high == 20:
                    for r in rows:
                        a, b = d[r.id, ch], d[r.id, 1]
                        detail.append(
                            {
                                "id": r.id,
                                "track": r.track,
                                "phone": ch,
                                "delta": f"{a[0] - b[0]:.7f}",
                                "low": f"{a[1] - b[2]:.7f}",
                                "high": f"{a[2] - b[1]:.7f}",
                                "bg_i": f"{a[3]:.7f}",
                                "bg_1": f"{b[3]:.7f}",
                            }
                        )
    write(dest / "levels.tsv", detail)
    write(dest / "gain.tsv", runs)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("python -IB audio.py WAV_DIRECTORY NEW_OUTPUT_DIRECTORY")
    dest = Path(sys.argv[2])
    dest.mkdir()
    run(Path(sys.argv[1]), dest)
    for name in ("gain.tsv", "expected.tsv", "levels.tsv", "coherent.tsv"):
        with (dest / name).open() as fp, (HERE / name).open() as ref:
            for x, y in zip(
                csv.DictReader(fp, delimiter="\t"),
                csv.DictReader(ref, delimiter="\t"),
                strict=True,
            ):
                assert x.keys() == y.keys()
                for key in x:
                    if x[key] != y[key]:
                        assert abs(float(x[key]) - float(y[key])) < 1e-5, (
                            name,
                            key,
                            x[key],
                            y[key],
                        )
    print("All 21 linked rows and all four output tables reproduced.")
