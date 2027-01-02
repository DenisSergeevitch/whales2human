"""Local pulse prominence on 140b. No sound or original marks written."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np
import soundfile as sf

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
m, D, reader = s["m"], s["D"], s["READER"]


def peak(data, time):
    center = round(time*60000)
    if center < 1801 or center+1800 > len(data):
        raise ValueError("short audio")
    def window(index):
        return np.abs(np.diff(data[index-121:index+120]))
    central = window(center)
    control = [window(center+sign*60*ms).max() for sign in (-1, 1) for ms in range(12, 29, 4)]
    reference = np.median(control)
    ratio = central.max()/reference if reference > 0 else 0
    clip = np.max(np.abs(data[center-120:center+120])) >= .999
    idx = int(central.argmax()) + center - 120
    return D(idx)/60000, ratio, clip


def properties(a1, a2, y1, y2):
    early = a2 < y1+D(".05")
    def classify(g):
        return m["flags"](reader, [g])
    return [y1 <= a2 < y1+D(".125"), early, y2 > y1+D(".150"),
            classify(a2-a1), classify(y1-a1+D(".0625")),
            classify(y1-a1+(D(".025") if early else D(".0875")))]


def main(root):
    pins = {k: v for v, k in map(str.split, (s["HERE"].parent/"may-audio.sha256").read_text().splitlines())}
    rows, _ = m["select"](s["panels"](root)["140b"], 125, reader)
    complete = changed = passed = clipped = weak = 0
    print("clip A Y | peak ratios A1 A2 Y1 Y2 | clip mask | pass | changed wide early open observed mid bins")
    for a, y, *_ in rows:
        path = Path("S04")/(a.file+".flac")
        if sha256((root/path).read_bytes()).hexdigest() != pins[str(path)]:
            raise ValueError(path.name)
        data, fs = sf.read(root/path)
        assert data.ndim == 1 and fs == 60000
        times = a.t[:2]+y.t[:2]
        maxima, ratios, clips = zip(*(peak(data, t) for t in times))
        diffs = [int(x != z) for x, z in zip(properties(*times), properties(*maxima))]
        flags = [r >= 3 and not c for r, c in zip(ratios, clips)]
        complete += all(flags)
        changed += any(diffs)
        passed += sum(flags)
        clipped += sum(clips)
        weak += sum(r < 3 for r in ratios)
        print(a.file, a.line, y.line, *(f"{v:.4f}" for v in ratios),
              "".join(str(int(c)) for c in clips), int(all(flags)), *diffs)
    print("marks pass clipped weak", len(rows)*4, passed, clipped, weak)
    print("pairs all_pass any_change", len(rows), complete, changed)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
