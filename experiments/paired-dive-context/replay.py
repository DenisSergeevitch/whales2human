"""Pressure context and acceleration signs for the seven published cases in #1375."""

import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# S19A opening lines including header, then the signs on a,b near and earlier in #1375.
CASES = [
    (3512, 3607, "-+-+"),
    (2231, 2518, "+-++"),
    (2667, 2737, "-+--"),
    (2669, 2739, "++--"),
    (2671, 2741, "++++"),
    (2673, 2743, "++++"),
    (2688, 2758, "--++"),
]
# End times (s) and unusable pressure samples from tools/s06.py, for these six tags.
END = {"119a": 33440, "119b": 31580, "090a": 36851, "090b": 32480, "091a": 31520, "091b": 29540}
FAULTS = {
    "119a": [(0, 1.2)],
    "119b": [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)],
    "090b": [(0, 1.0)],
    "091b": [(0, 1.1)],
}


def inputs(root):
    manifest = Path(__file__).resolve().parents[1] / "dive-depth.sha256"
    files = {
        path: digest for digest, path in (s.split() for s in manifest.read_text().splitlines() if s)
    }

    def checked(name):
        path = root / name
        if name.startswith("S19A/") and not path.exists():
            path = root / "retagged.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != files[name]:
            raise ValueError(f"Unexpected version of {path.name}")
        return path

    table = checked("S19A/dswp-2014-2016-retagged-maor-2025.csv")
    with table.open(encoding="utf-8-sig", newline="") as src:
        labels = dict(enumerate(csv.DictReader(src), 2))
    tags = {}
    for tag, end in END.items():
        year = "14" if tag.startswith("119") else "15"
        path = checked(f"S06/sw{year}_{tag}prh10.mat")
        mat = loadmat(path, squeeze_me=True, variable_names=["p", "A", "fs"])
        assert mat["fs"] == 10
        p = mat["p"][: end * 10].copy()
        for start, stop in FAULTS.get(tag, []):
            p[round(10 * start) : round(10 * stop) + 1] = np.nan
        tags["sw" + tag] = p, mat["A"][: end * 10]
    return labels, tags


def sign(acc, t):
    def rms(start):
        i = int(np.ceil(start * 10 - 1e-8))
        delta = np.diff(acc[i : i + 10], axis=0)
        assert delta.shape == (9, 3) and np.isfinite(delta).all()
        return np.sqrt(np.mean(np.sum(delta**2, axis=1)))

    d = rms(t - 1.2) - rms(t - 2.2)
    return "+" if d > 0 else "-" if d < 0 else "0"


def pressure(p, t, level):
    i = int(np.floor(t * 10 + 1e-8))
    assert 52 <= i < len(p) and np.isfinite(p[i - 52 : i + 1]).all()
    speed = (p[i] - p[i - 50]) / 5
    if p[i] > level:
        start = int(np.flatnonzero(p[:i] <= level)[-1])
        stop = int(i + np.flatnonzero(p[i:] <= level)[0])
        block = p[start : stop + 1]
        assert np.isfinite(block).all()
        if block.max() >= 200:
            return (start, stop), t - start / 10, p[i], speed
    return None, None, p[i], speed


def audit(rows, tags, level=22.5, shift=0, detail=False):
    groups = defaultdict(list)
    excerpts = set()
    by_date = defaultdict(list)
    for i, j, expected in CASES:
        left, right = rows[i], rows[j]
        assert left["Date"].replace("מרץ", "03") == right["Date"]
        excerpts.add((left["REC"], right["REC"]))
        for k in (i, j):
            assert all(rows[k][f] == rows[k + 1][f] for f in ("Tag", "Date", "REC"))
            assert float(rows[k]["TsTo"]) < float(rows[k + 1]["TsTo"])
        roles = [float(rows[k]["Focal"]) for k in (i, j, i + 1, j + 1)]
        assert roles in ([1, 0, 0, 1], [0, 1, 1, 0])
        pair = (left["Tag"], right["Tag"])
        times = [float(q["TsTo"]) + shift for q in (left, right)]
        a, b = [pressure(tags[k][0], t, level) for k, t in zip(pair, times, strict=True)]
        key = (pair, a[0], b[0]) if a[0] and b[0] else None
        groups[key].append(i)
        if detail:
            # Check the prior direction reported for every opening, including the shallow case.
            assert a[3] > 0 and b[3] > 0
            signs = "".join(
                sign(tags[k][1], t - delay)
                for delay in (0, 3)
                for k, t in zip(pair, times, strict=True)
            )
            assert signs == expected, (i, signs, expected)
            by_date[right["Date"]].append([int(s in ("++", "--")) for s in (signs[:2], signs[2:])])
            elapsed = f"{min(a[1], b[1]):.1f}" if key else "-"
            print(f"{i}/{j} {a[2]:.1f} {b[2]:.1f} {a[3]:.2f} {b[3]:.2f} {elapsed} {signs}")
    assert len(excerpts) == 4
    if detail:
        for key, lines in groups.items():
            print("Opening rows", lines, "paired bounds", key)
        scores = list(by_date.values())
        assert sorted(map(len, scores)) == [1, 1, 5]
        print("Near and earlier counts", np.vstack(scores).sum(axis=0).tolist())
        print(
            "Equal-date percentages",
            np.mean([np.mean(s, axis=0) for s in scores], axis=0).round(4) * 100,
        )
        print(
            "Without 1 April",
            np.vstack([v for d, v in by_date.items() if d != "01-04-2015"]).sum(axis=0).tolist(),
        )
    return sorted(tuple(lines) for key, lines in groups.items() if key), groups.get(None, [])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("python -I replay.py PATH_TO_INPUTS (assertions required)")
    raw = inputs(Path(sys.argv[1]))
    print("S19A lines, depths in m, prior 5 s speeds in m/s, shorter elapsed s, signs near/earlier")
    grouping = audit(*raw, detail=True)
    assert grouping == ([(2231,), (2667, 2669, 2671, 2673, 2688)], [3512])
    for boundary in (10, 15, 20, 22.5, 30, 50):
        for offset in (-0.1, 0, 0.1):
            assert audit(*raw, boundary, offset) == grouping
    print("All 28 acceleration signs reproduced. Same membership in 18 pressure checks.")
