"""Optional post hoc diagnostic. Change training and test posture separately."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

import numpy as np


def reference(root, inputs):
    """Use the original T-921 windows with the T-2647 transform and T-936 fits."""
    from scipy.io import loadmat

    exp = root/"experiments"
    motion = run_path(str(exp/"motion_context_windows.py"))
    calc = run_path(str(exp/"motion_transfer_test.py"))
    repair = run_path(str(exp/"nose-axis"/"frame.py"))
    with redirect_stdout(StringIO()):
        raw = list(motion["cases"](inputs))
    full = []
    tag = None
    for d, k, p, a, v, z in raw:
        if k != tag:
            tag = k
            path, = (inputs/"S06").glob(f"sw??_{k}prh10.mat")
            target = path.name[:9]
            angles = None
            if repair["read"](target, False):
                sensor = loadmat(path, squeeze_me=True)
                fixed = repair["put_right"](sensor, target, whole=True)
                angles = np.stack([fixed[f].astype(sensor[f].dtype)
                                   for f in ("pitch", "roll", "head")])
                del fixed, sensor
        w = v.copy()
        if angles is not None:
            j = (a.start+sum(a.gaps[:3])) // 1_000_000
            w[1:] = angles[:, j-120:j+62]
        full.append((d, k, p, a, w, z))

    def replay(train, test, expected):
        keys = [(d, t, p.row, a.row) for d, t, p, a, *_ in raw]
        if keys != [r[:4] for r in expected]:
            raise ValueError("different candidate list")
        mixed = [pair[test if pair[0][1] in motion["ALT"] else train]
                 for pair in zip(raw, full)]
        # Stop the iterator after the two supported panels. No May data here.
        with redirect_stdout(StringIO()):
            results = calc["evaluate"](mixed, False, False)
            next(results)
            label, metrics, _, _, _ = next(results)
        if label[2] != "alternate":
            raise ValueError("unexpected test panel")
        return metrics[:, [0, 2, 4, 5, 6]] - metrics[:, [1, 3, 3, 3, 3]]
    return replay


def main(root, inputs, check):
    recount = run_path(str(Path(__file__).with_name("recount.py")))
    data = recount["samples"](root/"experiments", inputs)
    before, after = data["raw"], data["whole"]
    compare = reference(root, inputs) if check else None
    for x, y in zip(before, after, strict=True):
        if x[:5] != y[:5] or x[-1] != y[-1]:
            raise ValueError("the candidate or the target changed")
    print("gains T-921 history, T-936 unordered, second, third, ensemble")
    for label, train, test in [("raw", 0, 0), ("train", 1, 0), ("test", 0, 1), ("whole", 1, 1)]:
        rows = [pair[test if pair[0][4] else train] for pair in zip(before, after)]
        results = []
        for panel, day, n, vals in recount["daily"](rows):
            if panel == "alternate":
                gains = vals[[0, 2, 4, 5, 6]] - vals[[1, 3, 3, 3, 3]]
                print(label, day, n, *(f"{v:+.9f}" for v in gains))
                results.append(gains)
        x = np.array(results)
        if compare:
            alt = compare(train, test, rows)
            np.testing.assert_allclose(x, alt, rtol=0., atol=1e-9)
            print(label, "checked", x.size, "max error", abs(x-alt).max())
        omissions = (x.sum(0)-x)/(len(x)-1)
        for key, v in [("mean", x.mean(0)), ("min-omit", omissions.min(0)),
                       ("max-omit", omissions.max(0))]:
            print(label, key, *(f"{z:+.9f}" for z in v))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--check", action="store_true", help="repeat with published methods")
    args = parser.parse_args()
    main(args.root, args.inputs, args.check)
