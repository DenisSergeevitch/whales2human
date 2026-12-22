"""Post hoc timing stress for T-1472, with the original 592 targets."""
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf
import xlrd


def replay(root):
    h = runpy.run_path(str(Path(__file__).with_name("id_bootstrap.py")))
    train = h["load"](root, False)[0]
    ref = h["load"](root, True)[0]
    targets = {(r["name"], r["k"]): r["y"] for r in ref if r["y"]}
    assert len(targets) == 592
    trials = {}
    for name, pair in sorted(h["paths"](root, True).items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == 96000
        sheet = xlrd.open_workbook(str(pair[".xls"])).sheet_by_index(0)
        rows = dict.fromkeys(tuple(round(t*fs) for t in sheet.row_values(i)
                                   if t != "") for i in range(sheet.nrows))
        times = np.array(sorted(t for r in rows for t in r))
        errors = [(("shift", d, 0), d) for d in (0, -96, 96, -192, 192)]
        # Reuse the same seed across widths, advancing through files.
        if not trials:
            streams = {d: [np.random.default_rng(s) for s in range(10)]
                       for d in (48, 96, 192, 384)}
        for d, rngs in streams.items():
            for seed, rng in enumerate(rngs):
                errors.append((("jitter", d, seed), rng.integers(-d, d+1, len(times))))
        for key, error in errors:
            rows_out = trials.setdefault(key, [])
            noisy = times+error
            order = noisy.argsort(kind="stable")
            for j in range(len(order)-3):
                ids = order[j:j+4]
                t = noisy[ids]
                if (min(np.diff(t)) <= 576 or t[-1]-t[0] > 57600
                        or t[0] < 3168 or t[-1]+288 >= len(x)):
                    continue
                features = h["features"](x[:, 0], t, 96)
                if features is not None:
                    y = targets.get((name, ids[0]), 0) if np.all(np.diff(ids) == 1) else 0
                    rows_out.append(dict(x=features, y=y))
    for key, rows in trials.items():
        pred = h["predict"](train, rows)[:, 2]
        hits = sum((pred != 0) & (pred == [r["y"] for r in rows]))
        n = sum(pred != 0)
        print(*key, hits, n-hits, hits/n, hits/592)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
