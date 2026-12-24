"""Post-review diagnostic of the fixed March 31 motion-adjustment fold."""

import argparse
from pathlib import Path
from runpy import run_path


def contrast(values, labels, mask):
    return values[mask & labels].mean() - values[mask & ~labels].mean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--s06", type=Path, required=True)
    args = parser.parse_args()

    check = run_path(str(Path(__file__).with_name("check.py")))
    np = check["np"]
    rows, _, _ = check["reconstruct"](*check["read"](args.retag, args.s06))
    is_march = np.asarray([r[0] == "2015-03-31" for r in rows])
    features = np.asarray([r[5] for r in rows])
    observed = np.asarray([r[4] for r in rows])
    x, y = features[~is_march], observed[~is_march]
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    design = np.vstack(((x-center)/scale, np.eye(x.shape[1])))
    target = np.r_[y-y.mean(), np.zeros(x.shape[1])]
    beta = np.linalg.lstsq(design, target, rcond=None)[0]
    predicted = y.mean() + ((features[is_march]-center)/scale) @ beta
    actual = observed[is_march]
    march_rows = [r for r in rows if r[0] == "2015-03-31"]
    restored = np.asarray([bool(r[3]) for r in march_rows])
    labels = np.asarray([bool(r[2]) for r in march_rows])
    assert restored.sum() == 4 and np.all(~labels[restored])
    assert np.all(predicted[restored] > 180)
    print("March 31 restored predictions (degrees):", *map(round, predicted[restored]))
    print("March 31 observed range on restored cases:", *map(round, (actual[restored].min(), actual[restored].max())))
    depths = features[is_march][restored, 8]
    print(f"Co-tag depth across restored cases: {depths.min():.0f} to {depths.max():.0f} m")
    print(f"Co-tag depth in training: {round(x[:, 8].min())} to {round(x[:, 8].max())} m")
    print(f"March 31 fold MSE: {np.mean((predicted-actual)**2):.1f} versus "
          f"{np.mean((y.mean()-actual)**2):.1f} for the training-mean baseline")
    starts = np.r_[0, np.flatnonzero(np.diff([r[1] for r in march_rows]) > 120) + 1, len(march_rows)]
    residual = actual - predicted
    for start, stop in zip(starts[:-1], starts[1:]):
        episode = np.zeros(len(march_rows), dtype=bool)
        episode[start:stop] = True
        if not (episode & restored).any():
            continue
        retain = episode & ~restored
        assert len(set(labels[retain])) == 2
        print(f"Restored episode residual contrast change: "
              f"{contrast(residual, labels, episode)-contrast(residual, labels, retain):+.2f} degrees")
    raw_changes = []
    start = 0
    for stop in range(1, len(rows) + 1):
        if (stop < len(rows) and rows[stop][0] == rows[start][0]
                and rows[stop][1] - rows[stop-1][1] <= 120):
            continue
        group = rows[start:stop]
        start = stop
        keep = np.asarray([not r[3] for r in group])
        label = np.asarray([bool(r[2]) for r in group])
        values = np.asarray([r[4] for r in group])
        if len(set(label[keep])) == 2 and (~keep).any():
            change = contrast(values, label, np.ones(len(group), dtype=bool)) - contrast(values, label, keep)
            raw_changes.append((group[0][0], change))
    print("Raw contrasts in affected episodes:", ", ".join(f"{d}: {v:+.2f}" for d, v in raw_changes))


if __name__ == "__main__":
    main()
