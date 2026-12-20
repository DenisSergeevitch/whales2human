"""T-137. Earlier tempo changes in an identified pair. Read figures in memory."""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from scipy.signal import find_peaks

SHA = "7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa"
# Page, expected orange/teal counts, first and last ticks, orange track name.
PLOTS = {
    3: (37, (102, 95), (91.5, 34), (834.5, 48), "Ali"),
    8: (16, (82, 53), (38.5, 0), (800, 22), "Ali"),
    4: (32, (142, 74), (38.5, 48), (766, 66), "Daren"),
    9: (34, (79, 49), (91.5, 26), (834.5, 40), "Daren"),
}
NAMES = ("last", "partner", "own", "six", "reverse", "both", "older")
RUNS = 999


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Use the pinned v1 PDF")
    doc = PdfReader(path)
    output = {}
    for scene, (page, counts, _, _, first) in PLOTS.items():
        assets = doc.pages[page-1]["/Resources"]["/XObject"]
        image, = [v.get_object() for v in assets.values() if v.get_object()["/Subtype"] == "/Image"]
        assert (image["/Width"], image["/Height"]) == (1946, 2149)
        pixels = np.frombuffer(image.get_data(), np.uint8).reshape((2149, 1946, 3))
        r, g, b = pixels[420, 964+35:964+836].T.astype(float)
        # Basis and thresholds from PR #130, applied also to S3b and S5b.
        coef = np.linalg.solve([[38, -51], [30, 14]], np.stack([r-g, g-b]))
        tracks = {}
        second = "Daren" if first == "Ali" else "Ali"
        for name, profile, expected in zip([first, second], coef, counts):
            cols = 35+find_peaks(profile, height=.16, prominence=.10, wlen=5)[0]
            assert len(cols) == expected
            tracks[name] = cols
        output[scene] = tracks
    return output


def times(scene, columns, rng=None):
    _, _, (x0, t0), (x1, t1), _ = PLOTS[scene]
    if rng is not None:
        columns = columns+rng.uniform(-.5, .5, len(columns))
    return t0+(columns-x0)*(t1-t0)/(x1-x0)


def valid(t, left, right):
    bad = np.r_[0, np.cumsum((np.diff(t) < .050) | (np.diff(t) > .600))]
    return (left >= 0) & (right < len(t)) & (bad[left.clip(min=0)] == bad[right.clip(max=len(t)-1)])


def trend(t, idx):
    u = (t[idx-3]-t[idx-6])/3
    v = (t[idx]-t[idx-3])/3
    return v, np.clip(v/u-1, -.25, .25)


def cases(a, b, label="", details=False, check=None):
    """Stop at the first exclusion. Indices count stems from the left."""
    j = np.arange(len(b))
    i = np.searchsorted(a, b-.100, side="right")-1
    counts = Counter()
    for reason, ok in [("B history", valid(b, j-6, j)),
                       ("no recent A", (i >= 0) & (b-a[i] <= .600)),
                       ("A history", valid(a, i-6, i)),
                       ("no third", j+3 < len(b)),
                       ("target gap", valid(b, j, j+3))]:
        counts[reason] = int((~ok[j]).sum())
        j = j[ok[j]]
    i = i[j]
    v, own = trend(b, j)
    _, cue = trend(a, i)
    h = np.searchsorted(a, b[j]-1.100, side="right")-1
    stale = np.zeros(len(j))
    use = valid(a, h-6, h)
    stale[use] = trend(a, h[use])[1]
    y = (b[j+3]-b[j])/3
    delta = v*cue/4
    self_update = v*(1+own/2)
    prediction = np.column_stack([v, v+delta, self_update, (b[j]-b[j-6])/6,
                                  v-delta, self_update+delta, v*(1+stale/4)])
    errors = 1000*np.abs(prediction-y[:, None])
    if label:
        print("exclude", label, len(b), dict(counts), "eligible", len(j),
              "A marks", len(set(i)), "older", int(use.sum()))
    if check and len(j):
        pixel, subsets, balanced = check
        # Equal three-gap spans are exactly flat in pixel units.
        def sign(x):
            return np.where(np.abs(x) < 1e-12, 0, np.sign(x))

        subsets["not under way"].extend(errors[(sign(cue) != 0) & (sign(cue)*sign(own) <= 0)])

        def isolated(t, other, start, end):
            return np.min(np.abs(t[start:end, None]-other)) > pixel+1e-10

        for z, (x, k) in enumerate(zip(i, j)):
            if isolated(a, b, x-6, x+1) and isolated(b, a, k-6, k+4):
                subsets["separated"].append(errors[z])
        balanced.append(np.mean([errors[i == k].mean(axis=0) for k in np.unique(i)], axis=0))
    if details:
        for z, k in enumerate(j):
            print("case", label, i[z]+1, k+1, h[z]+1 if use[z] else 0,
                  f"{b[k]:.6f}", f"{cue[z]:+.7f}", f"{1000*y[z]:.6f}",
                  *(f"{1000*x:.6f}" for x in prediction[z]),
                  f"{errors[z,0]-errors[z,1]:+.6f}")
    return j, y, v, cue, errors


def summarize(label, errors):
    if not len(errors):
        print(label, "no cases")
        return
    gain = errors[:, 0]-errors[:, 1]
    print(label, len(errors), "W/T/L", int((gain > 1e-9).sum()),
          int((abs(gain) <= 1e-9).sum()), int((gain < -1e-9).sum()),
          *(f"{x:.5f}" for x in errors.mean(axis=0)), "gain", f"{gain.mean():+.5f}")


def analyze(plots, selected, details):
    rng = np.random.default_rng(130)
    scores, disjoint, rotations, means = [], [], [], []
    for scene in selected:
        t = {k: times(scene, x) for k, x in plots[scene].items()}
        all_errors, separate, shifted = [], [], []
        subsets, balanced = {"not under way": [], "separated": []}, []
        step = float(np.diff(times(scene, np.array([0, 1])))[0])
        for recipient, partner in [("Ali", "Daren"), ("Daren", "Ali")]:
            label = f"{scene} {recipient}"
            j, y, v, cue, err = cases(t[partner], t[recipient], label, details,
                                      (step, subsets, balanced))
            summarize(label, err)
            if not len(j):
                continue
            all_errors.extend(err)
            last = -3
            for k, row in zip(j, err):
                if k >= last+3:
                    separate.append(row)
                    last = k
            rotation = [1000*np.abs(v*(1+np.roll(cue, q)/4)-y).sum()
                        for q in range(1, max(len(j), 2))]
            shifted.append(np.array(rotation))
        if not all_errors:
            print("empty scene", scene)
            return
        n = len(all_errors)
        summarize(f"scene {scene}", np.array(all_errors))
        summarize(f"separate {scene}", np.array(separate))
        for key, rows in subsets.items():
            summarize(f"post hoc {scene} {key}", np.array(rows))
        print("post hoc", scene, "donor balanced", np.mean(balanced, axis=0)[:2])
        scores.append(np.mean(all_errors, axis=0))
        disjoint.append(np.mean(separate, axis=0))
        rotations.append(sum(rng.choice(x, size=RUNS) for x in shifted)/n)
        means.append(sum(x.mean() for x in shifted)/n)
    for name, values in [("pooled", scores), ("disjoint", disjoint)]:
        avg = np.mean(values, axis=0)
        print(name, *(f"{x:.6f}" for x in avg), "gain", f"{avg[0]-avg[1]:+.6f}")
    obs = np.mean(scores, axis=0)[1]
    print("rotated", np.mean(means), "tail",
          (1+np.sum(np.mean(rotations, axis=0) <= obs+1e-9))/(RUNS+1))

    rng = np.random.default_rng(131)
    gains = []
    sizes = []
    for _ in range(RUNS):
        groups = []
        n = 0
        for scene in selected:
            x, z = [times(scene, col, rng) for col in plots[scene].values()]
            errors = np.vstack((cases(x, z)[-1], cases(z, x)[-1]))
            if len(errors):
                groups.append((errors[:, 0]-errors[:, 1]).mean())
                n += len(errors)
        if len(groups) == len(selected):
            gains.append(np.mean(groups))
            sizes.append(n)
    if sizes:
        print("jitter", len(sizes), min(sizes), max(sizes), np.quantile(gains, [.025, .5, .975]))
    else:
        print("jitter no supported draws")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    traces = read(args.pdf)
    print("MAE ms", *NAMES)
    for pair in [(3, 8), (4, 9)]:
        print("scenes", pair)
        analyze(traces, pair, args.details)
