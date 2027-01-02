"""Post hoc training exclusion on the same corrected test windows as score.py."""
from pathlib import Path
import runpy
import sys
import warnings

import numpy as np
import rdata

audit = runpy.run_path(str(Path(__file__).with_name("score.py")))
side = audit["side"]


def flagged(folder, tags):
    """Original R target rows whose inclusive k-6 through k span contains zero."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        frame = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
    bad = {}
    for name, data in frame.groupby("Tag_ID", observed=True):
        key = name[-4:]
        if key not in tags:
            continue
        data = data.sort_values("Start_UTC")
        rows = data.index.to_numpy(int)
        np.testing.assert_array_equal(tags[key].row, rows)
        np.testing.assert_allclose(tags[key].t, 10*data.Start_UTC.to_numpy(float), rtol=0, atol=1e-4)
        zero = data.UPAS_tsince.to_numpy(float, na_value=np.nan) == 0
        bad[key] = {rows[k] for k in range(6, len(rows)) if zero[k-6:k+1].any()}
    return bad


def main(folder):
    tags = side["parent"]["source"]["read"](folder, False)
    events = audit["clock"]["read_starts"](folder / "experiment_clean.RData")
    label, fixed, shift = next(audit["versions"](tags, events))
    assert label == "events +0 ms" and shift == 0
    bad = flagged(folder, tags)
    full, kept = [], []
    for group, pair in side["EARLY"].items():
        rows = side["windows"](tags, pair)
        # Filter entire windows after screening, before expanding the two directions.
        drop = [any(k in bad[tag] for tag, k in zip(pair, r[1])) for r in rows]
        print(group, "eligible", len(rows), "dropped", sum(drop), "kept", len(rows)-sum(drop))
        assert drop == [i < (132 if group == "199" else 0) for i in range(len(rows))]
        full.append((pair, rows))
        kept.append((pair, [r for r, exclude in zip(rows, drop) if not exclude]))
    test = {g: (p, side["windows"](fixed, p)) for g, p in side["LATE"].items()}
    assert sum(len(rows) for _, rows in test.values()) == 1121
    for sample in (full, kept):
        train = side["design"](sample)
        windows = sum(len(rows) for _, rows in sample)
        assert len(train) == 2*windows
        print("training windows", windows)
        print("pair windows H C F C-H C-F H-F")
        scores = []
        for group, (pair, rows) in test.items():
            z = side["forecast"](train, pair, rows)[0][:3]
            assert np.isfinite(z).all()
            y = np.asarray([r[4] for r in rows])
            h, c, f = audit["loss"](z, y).mean(axis=(1, 2))
            scores.append([h, c, f, c-h, c-f, h-f])
            print(group, len(rows), audit["fmt"](scores[-1]))
        print("equal pairs", audit["fmt"](np.mean(scores, axis=0)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
