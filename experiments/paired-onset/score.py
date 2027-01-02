"""Profile the entire depth trajectory around each of nine published marks."""
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

CASES = [(1, 2609, 2700), (1, 2616, 2707), (3, 2629, 2720),
         (5, 2659, 2729), (5, 2664, 2734), (6, 2665, 2735),
         (6, 2673, 2743), (7, 2687, 2757), (7, 2697, 2767)]
WINS = {2616, 2659, 2687}
T = np.arange(-50, 71) / 10
LINE = np.column_stack((np.ones_like(T), T))


def inputs(folder):
    pins = (Path(__file__).resolve().parents[1] / "inputs.sha256").read_text().splitlines()
    files = [folder / "retag.csv"] + [folder / "S06" / f"sw15_091{x}prh10.mat" for x in "ab"]
    for path in files:
        key = str(path.relative_to(folder).as_posix())
        digest = sha256(path.read_bytes()).hexdigest()
        if not any(row.split() == [digest, key] for row in pins):
            raise ValueError(f"unverified {key}")
    with files[0].open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    tags = []
    for path in files[1:]:
        data = loadmat(path, variable_names=["fs", "p"], squeeze_me=True)
        assert data["fs"] == 10 and data["p"].ndim == 1
        tags.append(data["p"].astype(float))
    return rows, tags


def profile(y):
    def fit(basis):
        beta = np.linalg.lstsq(basis, y, rcond=None)[0]
        return float(np.mean((y - basis @ beta)**2)**0.5), float(beta[-1])

    hinges = []
    for j in range(-40, 61):
        error, delta = fit(np.column_stack((LINE, np.maximum(T - j/10, 0))))
        hinges.append((error, j, delta))
    target = [h for h in hinges if h[1] >= 2 and h[2] > 0]
    rivals = [(err, f"{j/10:+.1f}") for err, j, v in hinges if j < 2 or v <= 0]
    rivals += [(fit(LINE)[0], "line"), (fit(np.column_stack((LINE, T*T)))[0], "quad")]
    other, name = min(rivals, key=lambda x: x[0])
    err, j, v = min(hinges)
    if not target:
        return False, f"{j/10:+.1f} {v:+.5f} {err*1000:.3f} NA {name} NA"
    best, when, _ = min(target)
    gap = other - best
    return gap > 1e-10, (f"{j/10:+.1f} {v:+.5f} {err*1000:.3f} "
                         f"{when/10:+.1f} {name} {gap*1000:+.4f}")


def measure(pair, ticks, shift, axis):
    segments, axes, changes = [], [], []
    for p, k, end in zip(pair, ticks, (315200, 295400)):
        k += shift
        assert 11 < k - 59 and k + 70 < end <= len(p)
        if end == 315200:
            assert not k - 59 <= 64320 <= k + 70
        assert np.isfinite(p[k-59:k+71]).all()

        def d(j):
            return p[k+j-9:k+j+1].mean()

        axes.append(d(axis))
        changes.append((d(70)-d(20)-d(0)+d(-50))/5)
        segments.append(p[k-50:k+71])
    sign = np.sign(axes[1] - axes[0])
    return [(s*v, profile(s*y) if s else (False, "abstain"))
            for s, v, y in zip((sign, -sign), changes, segments)]


def main(folder):
    rows, tags = inputs(folder)
    robust = []
    print("block row role shift axis hit best_s dv_m/s rms_mm target_s rival gap_mm")
    for block, i, j in CASES:
        marks = [rows[i], rows[j]]
        assert [x["Tag"] for x in marks] == ["sw091a", "sw091b"]
        ticks = [int(10 * Fraction(x["TsTo"])) for x in marks]
        focal = [Fraction(x["Focal"]) for x in marks]
        assert sorted(focal) == [0, 1]
        a, b = focal.index(1), focal.index(0)
        hits = {key: [] for key in ("B", "A", "earlyB", "earlyA")}
        for dx in (0, -5, 5):
            for axis in (20, -1):
                here = measure(tags, ticks, dx, axis)
                past = measure(tags, ticks, dx-80, axis)
                if dx == 0 and axis == 20:
                    assert (here[b][0] > abs(here[a][0])) == (i in WINS)
                    assert (past[b][0] > abs(past[a][0])) == (i in {2659, 2673, 2687})
                for role, result in zip(hits, (here[b], here[a], past[b], past[a])):
                    hit, line = result[1]
                    hits[role].append(hit)
                    print(block, i, role, dx, axis, int(hit), line)
        robust.append([block, i, *(int(all(v)) for v in hits.values())])
    print("robust B A earlyB earlyA")
    for row in robust:
        print(*row)
    for subset in (robust, [r for r in robust if r[1] in WINS]):
        data = np.array(subset)
        print("n", len(data), "totals", *data[:, 2:].sum(axis=0))
        for group in sorted({r[0] for r in robust}):
            print("omit", group, *data[data[:, 0] != group, 2:].sum(axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
