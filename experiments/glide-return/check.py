"""Direct least-squares recount. The old control breakdown is post hoc."""

import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def detrend(y):
    design = np.column_stack((np.ones(len(y)), np.arange(len(y))))
    return y - design @ np.linalg.lstsq(design, y, rcond=None)[0]


def osc(y):
    # y is 300 unit A,M directions. Fit all candidate blocks together.
    found = []
    for p in (30, 40, 50, 60, 70, 80):
        w = np.lib.stride_tricks.sliding_window_view(y, 2 * p, axis=0)[::10]
        # time x start x sensor x component x cycle
        z = w.reshape(len(w), 2, 3, 2, p).transpose(4, 0, 1, 2, 3)
        r = detrend(z.reshape(p, -1)).reshape(z.shape)
        energy = np.sum(r**2, axis=(0, 3))
        cross = np.sum(r[..., 0] * r[..., 1], axis=(0, 3))
        ok = (energy >= 0.0004 * p).all((1, 2)) & (
            cross >= np.sqrt(energy.prod(2)) / 2
        ).all(1)
        if ok.any():
            found.append((int(np.argmax(ok)) * 10 + 1, p))
    return min(found, default=None)


def low(y, i):
    return all(
        (detrend(y[k - 49 : k + 1, :3]) ** 2).sum() < 0.02**2 * 50 for k in (i - 50, i)
    )


def main(path):
    _, groups, traces = run.inputs(path)
    original = {r["line"]: r for r in run.old.score(groups, 30)["partner"][0]}
    # Hold the published cohort fixed. Check cycles directly on the six files.
    for g in groups:
        t = g["listener"]
        d = loadmat(path / "S06" / f"sw15_{t[2:]}prh10.mat", variable_names=["A", "M"])
        y = np.hstack(
            [v / np.sqrt((v * v).sum(1, keepdims=True)) for v in (d["A"], d["M"])]
        )
        cues = run.old.episodes([c for c in g["cues"] if c["kind"] == "partner"])
        pre = post = 0
        quiet = []
        for c in cues:
            r = c["row"]
            i = int((r["t"] + r["dur"] + 1) * 10)
            f = int(np.ceil(r["t"] * 10)) - 1
            prev = osc(y[f - 299 : f + 1])
            after = osc(y[i + 1 : i + 301])
            pre += bool(prev)
            post += bool(after)
            if low(y, i) and low(y, f):
                quiet.append(r["line"])
            if r["line"] == 2544:
                print("2544", after, "control", osc(y[315360:315660]))
            if r["line"] not in original:
                continue
            print("original", r["line"], prev, after, "low", low(y, f), low(y, i))
            # Reconstruct the original ±10 min grid, carrying the exact shift
            # from the #76 rounding convention to both new windows.
            tag = g["tag"]
            end = round((r["t"] + r["dur"]) * 10)
            tally = np.zeros(5, int)
            for s in range(-6000, 6001, 50):
                j = end + s
                if (
                    not s
                    or tag.eligible(j, 30)
                    or any(abs(j - round(10 * a["t"])) <= 300 for a in g["cues"])
                ):
                    continue
                if not run.covered(t, traces[t], f + s - 299, i + s + 300):
                    raise ValueError("outside usable record")
                tally += np.array(
                    [
                        1,
                        tag.onset(j, 30),
                        bool(osc(y[f + s - 299 : f + s + 1])),
                        bool(osc(y[i + s + 1 : i + s + 301])),
                        low(y, f + s) and low(y, i + s),
                    ]
                )
            assert tally[1] / tally[0] == original[r["line"]]["p"]
            print("grid total, old, pre, post, low", tally)
        print(t, len(cues), "pre", pre, "post", post, "low", quiet)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
