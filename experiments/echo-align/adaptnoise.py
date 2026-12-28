"""Cross early fit and subtraction on identical late noise draws."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE))
import adapt
import numpy as np


def main(directory, manifest):
    data = {snr: adapt.data(directory, manifest, early_db=snr, shapes=["A", "B"])
            for snr in (15, 10)}
    fixed = data[15]["fixed", 15]
    keys = sorted(fixed)
    ids = sorted({i for k in keys for i in k})
    assert (len(keys), len(ids)) == (200, 100)
    omit = np.array([[i not in k for k in keys] for i in ids], dtype=int)
    pools = np.array([[set(k).isdisjoint(h) for h in keys] for k in keys])
    assert np.all(pools.sum(axis=1) == 193)

    def array(panel):
        assert sorted(panel) == keys
        return np.array([panel[k] if panel[k] is not None else [np.nan]*4 for k in keys])

    cal = array(fixed)
    assert np.isfinite(cal[:, :2]).all()
    np.testing.assert_array_equal(cal, array(data[10]["fixed", 15]))
    rows = []
    for shape in ("A", "B"):
        for rule in ("absolute", "adaptive"):
            calibration = cal[:, 1] - (cal[:, 0] if rule == "adaptive" else 0)
            cut = np.array([np.sort(calibration[m])[-155] for m in pools])

            def decide(fit, late, subtract):
                panel = array(data[fit][shape, late])
                if rule == "adaptive":
                    panel[:, 1:] -= array(data[subtract][shape, late])[:, :1]
                valid = np.isfinite(panel).all(axis=1)
                return (panel[:, 1:] >= cut[:, None]) & valid[:, None], valid.sum()

            ref, _ = decide(15, 10, 15)
            arms = [(15, 15, 15), (15, 10, 15), (10, 10, 10)]
            if rule == "adaptive":
                arms.extend([(15, 10, 10), (10, 10, 15)])
            for fit, late, subtract in arms:
                accepted, valid = decide(fit, late, subtract)
                for j, kind in enumerate(("echo", "other", "swap")):
                    diff = accepted[:, j].astype(int) - ref[:, j]
                    leave = omit @ diff
                    rows.append(dict(shape=shape, rule=rule, fit_db=fit, late_db=late,
                                     subtract_db=subtract if rule == "adaptive" else "",
                                     kind=kind, valid=valid, calls=accepted[:, j].sum(),
                                     gained=(diff > 0).sum(), lost=(diff < 0).sum(),
                                     omit_min=leave.min(), omit_max=leave.max()))
    with (HERE / "adaptnoise.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
