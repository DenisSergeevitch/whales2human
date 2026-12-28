"""One early delayed replacement with the nominal late tests unchanged."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE))
import adapt
from adapt import np, parent


def replace(left, right, taps, noise, early):
    ca, x = left
    cb, y = right
    weights = .4 * np.array([[.55, 0, -.8, .2, 0], [-.45, .75, 0, -.25, .1]])
    if (ca + cb) % 2:
        weights = weights[::-1]
    target = adapt.path(x[1], taps, weights, 1)
    scale = np.linalg.norm(target)
    delay_noise = noise[1][1] * scale * 10**(-15/20)
    np.testing.assert_array_equal(parent.normalize(target + delay_noise) * scale, early[1])
    other = parent.normalize(adapt.path(y[1], taps, weights, 1))
    changed = early.copy()
    changed[1] = parent.normalize(other * scale + delay_noise) * scale
    return changed


def main(directory, manifest):
    shapes = ("A", "B")
    nominal = adapt.data(directory, manifest, shapes=shapes)
    donors, _, _ = parent.inventory(directory, manifest)
    fixed = nominal["fixed", 15]
    keys = sorted(fixed)
    assert len(keys) == 200 and len(donors) == 100
    rng = np.random.default_rng(712771)
    changed = {s: [] for s in shapes}
    cuts = []
    for a, b in keys:
        scores = [[v[1], v[1]-v[0]] for k, v in fixed.items() if {a, b}.isdisjoint(k)]
        assert len(scores) == 193
        cuts.append(np.sort(scores, axis=0)[-155])
        noise = [[parent.normalize(rng.standard_normal((960, 2))) for _ in range(2)]
                 for _ in range(4)]
        for shape in shapes:
            taps = adapt.SHAPES[shape]
            left, right = donors[a], donors[b]
            direct, early, candidates = adapt.draw(left, right, noise, taps, 15)
            def score(reference):
                return dict(adapt.late(direct, reference, candidates))[15]
            np.testing.assert_array_equal(score(early), nominal[shape, 15][a, b])
            changed[shape].append(score(replace(left, right, taps, noise, early)))

    rows = []
    omit = np.array([[d not in k for k in keys] for d in donors], dtype=int)
    for shape in shapes:
        original = np.array([nominal[shape, 15][k] for k in keys])
        for j, rule in enumerate(("absolute", "adaptive")):
            def calls(panel):
                v = np.array(panel)
                valid = np.isfinite(v).all(axis=1)
                return ((v[:, 1:] - j*v[:, :1] >= np.array(cuts)[:, j, None])
                        & valid[:, None]), valid.sum()
            before, n = calls(original)
            after, m = calls(changed[shape])
            for i, kind in enumerate(("echo", "other", "swap")):
                delta = after[:, i].astype(int) - before[:, i]
                leave = omit @ delta
                rows.append(dict(shape=shape, rule=rule, kind=kind, valid_before=n,
                                 valid_after=m, intact=before[:, i].sum(),
                                 changed=after[:, i].sum(), gains=(delta > 0).sum(),
                                 losses=(delta < 0).sum(), omit_min=leave.min(),
                                 omit_max=leave.max()))
    with (HERE / "adaptwrong.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
