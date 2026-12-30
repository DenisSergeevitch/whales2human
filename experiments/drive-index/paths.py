"""Competing drive peaks, selected before using nominal positions. Two reference paths."""
import csv
from itertools import groupby
import math
from pathlib import Path
from statistics import mean
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recount as rc

LINKS = [(80, 78), (81, 79), *((k, k) for g in rc.GRIDS for k in g)]
MODELS = ("image", "other", "half", "extra")


def maxima(x, y, start):
    import numpy as np
    from scipy.signal import correlate

    a = x[start:start + 10000]
    b = y[start - 1000:start + 75000]
    a, b = a - a.mean(), b - b.mean()
    total = np.r_[0., b.cumsum()]
    energy = np.r_[0., (b * b).cumsum()]
    scale = energy[10000:] - energy[:-10000] - (total[10000:] - total[:-10000])**2 / 10000
    assert scale.min() > 0
    scores = correlate(b, a, mode="valid", method="fft") / np.sqrt(np.sum(a * a) * scale)
    r = abs(scores)
    p = r.argmax()
    ok = (r[1:-1] > r[:-2]) & (r[1:-1] >= r[2:]) & (r[1:-1] >= .15)
    candidates = sorted((i for i in np.flatnonzero(ok) + 1 if abs(i - p) >= 60),
                        key=lambda i: (-r[i], i))
    # Store signed peak relative to sign of the dominant one.
    rivals = [f"{i-p}:{scores[i]*np.sign(scores[p]):.10f}" for i in candidates]
    return p - 1000, " ".join(rivals)


def geometry(x, b):
    d = x[0][2]
    dist = {k: math.dist(x[0], r) for k, r in zip(rc.BUOYS, x[1:])}
    peer = min((k for k in rc.BUOYS if k != b), key=lambda k: (abs(dist[b] - dist[k]), k))

    def gap(k, depth):
        h = x[rc.BUOYS.index(k)+1][2]
        assert h > 0 and depth > 0
        if dist[k] < abs(depth - h):
            return "impossible"
        v = math.sqrt(dist[k]**2 + 4 * depth * h)
        return f"{100000*(v-dist[k])/1469.1:.8f}"

    return [peer, gap(b, d), gap(peer, d), gap(b, d / 2), gap(b, 1.5 * d)]


def generate(cache, output):
    import numpy as np
    import measure
    measure.verify(cache)
    r = rc.read(HERE / "peaks.tsv")
    with output.open("x", newline="", encoding="ascii") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("slot", "start", "buoy", "window", "delay", "competitors",
                      "peer", *MODELS))
        for i, j in LINKS:
            x, _ = measure.filtered(cache / f"v{i}.speaker.f32")
            pos = np.fromfile(cache / f"x{j}.f64", "<f8").reshape(5, 3)
            for b in rc.BUOYS:
                y, _ = measure.filtered(cache / f"p{j}.{b}.f32")
                for w, a in enumerate((3000, 20000)):
                    lag, peaks = maxima(x, y, a)
                    assert lag == r[i, j, b, "speaker", 0][0][w]
                    out.writerow((i, j, b, w + 1, lag, peaks, *geometry(pos, b)))


def conflicts(r, i, j, b, w):
    t, strong, _, _ = r[i, j, b, "speaker", 0]
    if not strong:
        return []
    disagreement = []
    for h in rc.useful(r, i):
        lag, good, _, _ = r[i, j, b, h, 0]
        d = lag[w] + r[i, i, "-", h, 0][0][w] - t[w]
        if good and abs(d) > 100:
            disagreement.append(d)
    return disagreement


def check(r, row):
    i, j, b, w = int(row["slot"]), int(row["start"]), row["buoy"], int(row["window"])
    delta = conflicts(r, i, j, b, w - 1)
    peaks = [(int(a), float(c)) for a, c in (x.split(":") for x in row["competitors"].split())]
    nearest = sorted(peaks, key=lambda z: (abs(z[0]), z[0]))
    if len(delta) < 2:
        return None
    print(i, j, b, w, "diff", *delta, "strongest rival", peaks[:1],
          "image/other/half/extra", *(row[m] for m in MODELS))
    result = {}
    for version, subset in (("strongest", peaks[:1]), ("closest", nearest[:1]),
                            ("any", peaks), ("any_opposite", [q for q in peaks if q[1] < 0])):
        ok = [p for p, height in subset if sum(abs(x - p) <= 20 for x in delta) >= 2]
        result[version] = [int(any(abs(abs(p) - float(row[m])) <= 30 for p in ok))
                           if row[m] != "impossible" else 0 for m in MODELS]
    return (i, b), result


def replay(path):
    r = rc.read(HERE / "peaks.tsv")
    with path.open(encoding="ascii") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert [(int(a["slot"]), int(a["start"]), a["buoy"], int(a["window"])) for a in rows] == [
        (i, j, b, w) for i, j in LINKS for b in rc.BUOYS for w in (1, 2)]
    print("all windows", len(rows), "no rival", sum(not row["competitors"] for row in rows))
    print("impossible controls", sum(row[m] == "impossible" for row in rows for m in MODELS))
    data = [z for row in rows if (z := check(r, row)) is not None]
    cases = {k: [x for _, x in grp] for k, grp in groupby(data, key=lambda v: v[0])}
    print("conflict cases/number of windows", {k: len(a) for k, a in cases.items()})
    for version in ("strongest", "closest", "any", "any_opposite"):
        scores = {}
        for i, _ in LINKS:
            windows = [a for (k, _), a in cases.items() if k == i]
            if windows:
                scores[i] = [mean(mean(v[version][m] for v in a) for a in windows)
                             for m in range(4)]
        print(version, scores)
        if 80 not in scores or 81 not in scores or sum(k in (80, 81) for k, _ in cases) < 3:
            print("insufficient November coverage")
        else:
            values = [mean(v) for v in zip(scores[80], scores[81])]
            ok = (values[0] >= .75 and min(scores[80][0], scores[81][0]) >= .5
                  and values[0] > max(values[1:]))
            print(version, "November", values, "meets thresholds", ok)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    if len(sys.argv) == 3:
        generate(Path(sys.argv[1]), Path(sys.argv[2]))
        replay(Path(sys.argv[2]))
    else:
        replay(HERE / "paths.tsv")
