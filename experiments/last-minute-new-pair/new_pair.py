"""Two frozen predictions of T-1405 on a pair that was not used to find them.

new_pair.py S06 retag.csv --clock   the clock of the pair, from codas that both tags list; no sensor file is opened
new_pair.py S06 retag.csv --old     the same count on the five old dates, to check the code
new_pair.py S06 retag.csv           the score on 133a and 133b
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "last-minute"))
import last_minute as m  # noqa: E402

PAIR, FILES, OFFSET = "sw16_133", {"a": "sw16_133aprh10.mat", "b": "sw16_133bprh13.mat"}, 109.28
QUIET, AFTER = 120.0, 120.0


def table(path):
    assert m.digest(path) == m.RETAG, "a different coda table"
    out = {"a": [], "b": []}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in ("sw133a", "sw133b"):
                n = int(float(r["nClicks"]))
                out[r["Tag"][-1]].append((float(r["TsTo"]), [float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]))
    return out


def clock(rows):
    d = np.array([s - t for s, x in rows["a"] for t, y in rows["b"] if len(x) == len(y) >= 2 and np.abs(np.subtract(x, y)).max() < .004])
    best = max(d, key=lambda c: (np.abs(d - c) < .5).sum())
    return d[np.abs(d - best) < .5]


def new(folder, path):
    known = dict(reversed(line.split()) for line in (HERE / "inputs.sha256").read_text().splitlines())
    depth, codas, rows = {}, {}, table(path)
    m.PAIRS = {PAIR: {"a": 0, "b": OFFSET}}
    for x, name in FILES.items():
        f = Path(folder) / name
        assert m.digest(f) == known["S06/" + name], name
        v = loadmat(f, variable_names=["p", "fs"])
        depth[PAIR + x] = v["p"].ravel().astype(float), float(v["fs"].ravel()[0])
        codas[PAIR + x] = np.array(sorted((float(m.common(PAIR + x, t)), 0) for t, _ in rows[x]))
    return depth, codas


def count(depth, codas):
    """For stays left together and apart: how many, a coda in the last two minutes, a coda in the two minutes after."""
    out, unlisted = {True: [0, 0, 0], False: [0, 0, 0]}, 0
    span = {}
    for d in m.PAIRS:
        w = m.heard(codas, [t for t in codas if t.startswith(d)])
        span[d] = w.min() - 600, w.max() + 600
    for d, tags, begin, end, both, _ in m.shared(depth):
        if not span[d][0] <= end <= span[d][1]:
            unlisted += 1                      # the table lists no codas around this time of the day
            continue
        w = m.heard(codas, tags)
        k = out[both]
        k[0] += 1
        k[1] += bool(((w > max(begin, end - QUIET)) & (w <= end)).any())
        k[2] += bool(((w > end) & (w <= end + AFTER)).any())
    return out, unlisted


def verdict(k):
    (n, quiet, after), (m_, _, other) = k[True], k[False]
    if n < 2:
        return "too few joint departures"
    first = "held" if quiet == 0 else "failed"
    second = "failed" if after / n < .5 or (m_ and other / m_ >= after / n) else "held"
    return f"quiet before: {first}; coda after: {second}" + ("" if m_ else ", without departures apart to compare")


def main():
    if sys.argv[3:] == ["--clock"]:
        k = clock(table(sys.argv[2]))
        print(f"{len(k)} codas on both tags, 133a minus 133b {k.mean():.2f} s, spread {k.std():.3f} s")
        return
    old = sys.argv[3:] == ["--old"]
    k, unlisted = count(*(m.load if old else new)(sys.argv[1], sys.argv[2]))
    for name, both in (("together", True), ("apart", False)):
        n, quiet, after = k[both]
        print(f"left {name}: {n}; a coda in the last 2 min {quiet}, in the 2 min after the first departure {after}")
    print(f"stays outside the hours with listed codas: {unlisted}" + ("" if old else f"\n  -> {verdict(k)}"))


if __name__ == "__main__":
    main()
